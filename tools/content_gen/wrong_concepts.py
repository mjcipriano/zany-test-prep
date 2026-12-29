"""Wrong definitions written for each concept (see wrong_answers).

Two per term: a definition with a changed detail, a reversed direction or a
common mix-up. The concept engine adds the real definition of the closest
related term as the third wrong option.
"""
from __future__ import annotations

from .wrong_answers import concepts

WRONG = {}

WRONG["psy"] = concepts("""
independent variable :: a factor that a researcher holds constant for every participant in a study | the factor that differs by chance between groups and cannot be controlled
dependent variable :: the outcome a researcher predicts before any data have been collected | a characteristic of participants that the researcher cannot change, such as age
operational definition :: a general statement of what a concept means in everyday language | a prediction about how two variables in a study will be related
confounding variable :: a factor that is measured twice, before and after a study, to look for change | an outcome that turns out differently from what the hypothesis predicted
random assignment :: letting participants choose the group that they would prefer to join | placing participants into groups so that each group differs in a known way
random sampling :: choosing the participants who are easiest for the researcher to reach and recruit | choosing the people who answer an advertisement asking for volunteers for a study
case study :: a brief survey given once to a very large number of people | an experiment in which one variable is changed for a single group
naturalistic observation :: recording behavior in a laboratory where conditions can be controlled | asking people to report their own behavior on a questionnaire
correlational study :: research that changes one variable to see whether it causes a change in another variable | research that combines the results of many earlier studies of one question into a single result
double-blind procedure :: a procedure in which participants do not know which group they are in but the researchers who run it do | a procedure in which two researchers independently score every participant's results and compare them
informed consent :: a promise by participants that they will stay until the study is over | approval from an ethics board that a study may go ahead
debriefing :: telling participants at the start which group they have been placed in | removing participants' names from the data so that results stay private
action potential :: the short pause during which a neuron cannot fire again | the stable negative charge of a neuron that is not firing
neurotransmitter :: a chemical released by a gland that travels through the bloodstream | an electrical charge that jumps directly from one neuron to the next
reuptake :: the breakdown of a neurotransmitter by enzymes in the synapse | the release of a neurotransmitter from its vesicles into the synapse
myelin sheath :: the branching fibers of a neuron that receive incoming signals | a fatty covering on the cell body that blocks the transmission of impulses
agonist :: a drug that destroys the neurons that produce a neurotransmitter | a neurotransmitter that makes the receiving neuron more likely to fire
antagonist :: a hormone that opposes the effect of another hormone in the blood | a neurotransmitter that makes the receiving neuron less likely to fire
sympathetic nervous system :: the nerve cells in the spinal cord that carry out a reflex before the brain takes part | the division of the nervous system that carries touch and pain signals to the brain
parasympathetic nervous system :: the division of the central nervous system that controls sleep and dreaming | the nerves that carry commands from the brain to the skeletal muscles while the body is at rest
somatic nervous system :: the part of the peripheral nervous system that controls the glands and the internal organs | the part of the central nervous system that produces reflexes without involving the brain
endocrine system :: the body's network of neurons that send fast electrical signals to muscles | the body's set of glands that release neurotransmitters into synapses
hippocampus :: a brain structure essential for storing skills and habits such as riding a bicycle | a brain structure that relays incoming sensory signals to the cortex
amygdala :: a brain structure that controls breathing and heart rate | a brain structure that joins the two hemispheres
cerebellum :: the brain structure that controls heartbeat, breathing and other vital functions | the brain structure that plans voluntary movements and sends the commands to begin them
hypothalamus :: a brain structure that relays incoming sensory information to the cerebral cortex | a wide band of fibers through which the two halves of the brain share information
frontal lobe :: the region of the cerebral cortex that receives information about touch and body position | the region of the cerebral cortex that receives sounds and tells them apart
occipital lobe :: the region of the cerebral cortex that processes sounds | the region of the brain stem that controls movements of the eyes
Broca's area :: a region, usually in the right frontal lobe, that controls the recognition of faces | a region of the motor cortex that controls the muscles of the hands and fingers
Wernicke's area :: a region, usually in the right temporal lobe, involved in recognizing melodies | a region of the occipital lobe involved in reading printed words
REM sleep :: the deepest stage of sleep, with slow brain waves, little dreaming and difficulty in waking | the stage of sleep with rapid eye movements, during which sleepwalking and night terrors usually occur
circadian rhythm :: the body's roughly 90-minute cycle through the stages of sleep | the body's monthly cycle of rising and falling hormone levels
transduction :: the conversion of neural signals into conscious perceptions | the transmission of neural signals from one neuron to the next
sensory adaptation :: reduced sensitivity caused by damage to a sense organ | increased sensitivity to a stimulus that is repeated
top-down processing :: perception in which one sense is experienced through another | perception that happens without attention or awareness
bottom-up processing :: perception of movement in an object that is in fact standing still | perception that begins in the brain's memory stores before the senses respond
selective attention :: dividing awareness evenly among several tasks at once | failing to notice a large change in a visual scene
perceptual set :: the smallest difference between two stimuli that can be detected | a tendency to see objects as unchanging despite changes in the image
availability heuristic :: judging how likely something is by calculating its actual frequency | judging a later estimate by adjusting from the first number one heard
representativeness heuristic :: judging how likely something is from a carefully chosen random sample | judging a whole group by the first member of it that one happens to meet
confirmation bias :: the tendency to believe, after an outcome is known, that one saw it coming | the tendency to be more confident in one's judgments than the evidence supports
functional fixedness :: the inability to solve a problem for lack of knowledge | the inability to recall the usual name of a familiar object
framing :: the way the amount of information available changes how confident people feel | the way an early number pulls later estimates toward it
algorithm :: a rule of thumb that is quick but can lead to errors | a method that stops at the first answer that seems good enough
insight :: a solution copied from someone who has already solved the problem | a growing sense, step by step, of coming closer to a solution
mental set :: the tendency to believe, once the answer is known, that one would have found it | the tendency to give up on a problem after early failures
encoding :: the process of holding information in memory over time | the fading of information from memory as time passes
retrieval :: the process of keeping information in memory over a long period | the process of repeating information so that it does not fade
working memory :: the unlimited, permanent store that holds a person's knowledge, skills and experiences | the brief sensory record that holds an exact image or sound for a fraction of a second
implicit memory :: retention of facts and events that a person can consciously recall and describe | retention of information for a few seconds before it fades unless it is rehearsed
episodic memory :: a false memory of an event that other people have described | memory for tasks one intends to carry out in the future
semantic memory :: a brief record of a sight or a sound that lasts less than a second | memory of a plan to do something later
chunking :: repeating items over and over to keep them in mind | linking each item to a vivid image or a place
spacing effect :: the tendency for a single long study session to produce better retention than several short ones | the tendency to remember material better when tested in the same place where it was learned
proactive interference :: the fading of a memory simply because time has passed | the blocking of a painful memory from awareness
retroactive interference :: the loss of memories for events before an injury | the improvement of old memories by similar new ones
misinformation effect :: the forgetting of where and when a piece of information was first learned | the strengthening of a memory each time it is recalled and described accurately
serial position effect :: the tendency to recall items better when each is linked to a place | the tendency to recall the middle items of a list best
reliability :: the extent to which a test takes everyone the same time | the extent to which test scores form a bell-shaped curve
validity :: the extent to which a test is free of questions that are too difficult | the extent to which the people who take a test find it fair and interesting
standardization :: giving a test twice to the same people to see whether their scores stay the same | adjusting each person's score for age and schooling before comparing it with others
general intelligence :: a set of several unrelated mental abilities that operate independently of one another | the ability to understand and manage emotions in oneself and in other people
multiple intelligences :: the theory that everyone is born with a fixed amount of ability that schooling cannot change | the theory that intelligence has exactly three parts: analytical, creative and practical ability
fluid intelligence :: the ability to call up long lists of words and pictures exactly as they were first seen | the ability to work well with other people and to understand what they feel
crystallized intelligence :: the ability to come up with many new and unusual ideas in a short time | inborn ability that is unaffected by schooling or experience
stereotype threat :: the tendency to judge individuals by widely held beliefs about the group they belong to | the expectation of others that leads a person to behave in the way that was predicted
growth mindset :: the belief that abilities are set at birth and cannot change | the belief that success depends mainly on luck
Flynn effect :: the decline in an individual's test scores during old age | the tendency of extreme scores to move toward the average on retesting
object permanence :: the understanding that objects keep the same size when seen from far away | the ability to imitate an action that was seen some time earlier
conservation :: the ability to reason about ideas that are abstract or imaginary | the ability to sort objects into classes and subclasses
egocentrism :: a young child's belief that lifeless objects have feelings | an adolescent's refusal to follow rules set by adults
assimilation :: building a completely new schema for each new experience | forgetting an old schema once a new one is learned
accommodation :: losing a schema that has gone unused for a long time | repeating an action because of its pleasing result
secure attachment :: a bond in which an infant shows little distress when the caregiver leaves and avoids the caregiver on return | a bond in which an infant clings anxiously, is very upset by separation and is not comforted on reunion
authoritative parenting :: a parenting style in which parents take little part in the child's life | a parenting style that offers warmth but leaves every decision to the child
authoritarian parenting :: a parenting style that is uninvolved and offers neither rules nor support | a parenting style that is indulgent and avoids all confrontation with the child
identity versus role confusion :: Erikson's stage in which infants learn whether the world can be relied on | Erikson's stage in which young adults seek close relationships
critical period :: a time in adolescence when abstract reasoning first appears and schooling matters most | any period in which a child happens to be learning faster than other children
scaffolding :: support from a more skilled person that stays the same however much the learner improves | learning that takes place by watching a more skilled person and copying what that person does
theory of mind :: the understanding that one's own actions can make things happen in the world | the understanding that thinking develops through a fixed series of stages
""")

WRONG["psy"].update(concepts("""
classical conditioning :: learning in which a new behavior is built up step by step by rewarding tries that come closer and closer to it | learning in which a response to a stimulus weakens because the stimulus is presented again and again with no consequence
extinction :: the sudden return of a learned response after a pause, without any new pairing of the conditioned stimulus and the unconditioned stimulus | a passing drop in a learned response that comes from tiredness, illness or a full stomach and ends once the animal has rested
stimulus generalization :: responding only to the exact stimulus used in training | responding more strongly each time a stimulus is repeated
stimulus discrimination :: learning to respond to every stimulus that resembles the original | losing a response because the stimulus is no longer presented
positive reinforcement :: making a behavior more likely by giving a reward before it occurs | making a neutral stimulus pleasant by pairing it with a reward
negative reinforcement :: strengthening a behavior by rewarding it only some of the time | reducing a behavior by no longer rewarding it
positive punishment :: weakening a behavior by rewarding a different behavior | strengthening a behavior by following it with mild discomfort
negative punishment :: weakening a behavior by having it repeated many times | weakening a behavior by delaying the reward it earns
variable-ratio schedule :: reinforcement after an unpredictable amount of time | reinforcement after every single correct response
fixed-interval schedule :: reinforcement after a set number of responses | reinforcement at unpredictable times, with or without a response
observational learning :: learning through rewards and punishments alone | learning by sudden insight into a problem
latent learning :: learning that occurs only when each correct response is immediately rewarded | learning that is displayed at once but is quickly forgotten when rewards come to an end
fundamental attribution error :: the tendency to explain other people's behavior by the situation while underestimating their character | the tendency to assume that other people share one's opinions and would act as one does
self-serving bias :: the tendency to blame one's successes on luck and one's failures on lack of ability | the tendency to judge people by the group they belong to rather than as individuals
cognitive dissonance :: the discomfort felt when a person's beliefs conflict with a group's, which leads to conformity | the relief felt when actions and beliefs agree, which makes people resist all new information
conformity :: changing a group's view to match one's own | setting oneself apart from a group on purpose
obedience :: agreeing to a request made by a friend or equal | copying the behavior of an admired model
foot-in-the-door technique :: gaining agreement to a small request by first making a large one that is refused | gaining agreement by offering a good deal and then raising its cost
social facilitation :: improved performance on difficult, unfamiliar tasks in the presence of others | the calm that people feel when friends stay with them in a stressful situation
social loafing :: the tendency to perform worse on hard tasks when being watched | the tendency to lose self-awareness and restraint when part of a crowd
groupthink :: a pattern of decision making in which a group weighs so many alternatives that it cannot reach agreement | a pattern of decision making in which one member with authority decides everything and never asks the others
bystander effect :: the tendency for a person to be more likely to help when other people are present | the tendency to help others in the expectation that they will return the favor
group polarization :: the weakening of a group's opinion as members hear other views | the splitting of a group into two hostile camps after discussion
in-group bias :: the tendency to see members of other groups as all alike | the tendency to blame another group for one's troubles
conscientiousness :: the Big Five trait of being trusting, helpful and good-natured | the Big Five trait of being imaginative and curious
extraversion :: the Big Five trait of being imaginative and open to new ideas | the Big Five trait of being cooperative, kind and trusting
emotional stability :: the Big Five trait of being curious and imaginative; its low end prefers routine | the Big Five trait of being trusting and helpful; its low end is critical and competitive
projection :: a defense mechanism in which a person returns to the behavior of an earlier stage of development | a defense mechanism in which a person refuses to accept that a painful fact is true
displacement :: a defense mechanism in which unacceptable impulses are turned into socially valued activities | a defense mechanism in which a person acts in the opposite way to his or her real feelings
rationalization :: a defense mechanism in which a person pushes anxiety-arousing thoughts and memories out of conscious awareness | a defense mechanism in which a person deals with a threat by thinking about it in a detached, purely abstract way
self-efficacy :: a person's overall sense of his or her own worth | a person's belief that outcomes are controlled by outside forces
intrinsic motivation :: the desire to do whatever one's friends are doing | the desire to avoid failure at any cost
extrinsic motivation :: the desire to do something because of an inborn, unlearned instinct | the desire to reach one's full potential once basic needs are met
drive-reduction theory :: the idea that people are motivated to seek an optimal level of stimulation, neither too little nor too much | the idea that behavior is pulled by external rewards rather than pushed by internal needs
facial-feedback hypothesis :: the idea that people in every culture can read the basic emotions from a face | the idea that people hide their feelings by copying the faces of those around them
display rules :: inborn facial expressions shared by all cultures | laws that limit the public expression of opinions
general adaptation syndrome :: the immediate response to a sudden threat: a burst of energy to fight or flee | the three-stage process of learning: acquisition, extinction and recovery
problem-focused coping :: reducing stress by avoiding thoughts of its source | reducing stress by seeking comfort from friends
emotion-focused coping :: increasing stress by dwelling on one's reaction to it | reducing stress by never starting anything that might be difficult
learned helplessness :: active resistance that develops after repeated exposure to events one cannot control | passive resignation that is present from birth and is unaffected by experience
internal locus of control :: the belief that one's abilities are fixed and cannot be improved | the belief that one can succeed at one specific task
external locus of control :: the belief that other people's outcomes are determined by their character | the belief that effort always leads to success
eustress :: stress that is experienced as harmful and overwhelming | stress that lasts so long it exhausts the body
tend-and-befriend response :: a reaction to stress marked by attacking or fleeing its source | a reaction to stress marked by withdrawal and giving up
resilience :: the ability to avoid ever experiencing adversity | the tendency to blame oneself for setbacks
gratitude :: confidence in one's ability to handle future difficulties | pleasure taken in possessions, a habit linked to lower well-being
generalized anxiety disorder :: a disorder marked by a short spell of worry before one stressful event, which ends when the event is over | a disorder marked by excessive worry about having a serious illness despite medical reassurance
panic disorder :: a disorder marked by intense fear of being judged or embarrassed in social situations and avoidance of them | a disorder marked by sudden loss of muscle tone and attacks of sleep during a person's waking hours
specific phobia :: a mild, reasonable caution about a dangerous situation | an intense fear of being unable to escape from crowded places
obsessive-compulsive disorder :: a disorder marked by a rigid need for order and perfection that the person regards as reasonable and correct | a disorder marked by repeated checking of the body for signs of illness in spite of reassurance from doctors
posttraumatic stress disorder :: a disorder that follows a traumatic event, marked by a complete and permanent loss of all memory for it | a disorder present from early childhood, marked by fear of separation from caregivers and refusal to be alone
major depressive disorder :: a disorder marked by mild but long-lasting low mood on most days for at least two years, without the more severe symptoms | a disorder marked by a low mood that appears only in the weeks after a specific loss and lifts without any other symptoms
bipolar disorder :: a disorder in which mood changes with the seasons of the year | a disorder in which a person alternates between anxiety and episodes of panic
schizophrenia :: a disorder marked by loss of memory for personal information after a trauma | a disorder marked by distrust of others but no hallucinations or delusions
dissociative identity disorder :: a disorder in which a person feels that the world is not real | a disorder in which a person forgets his or her identity and travels away
antisocial personality disorder :: a disorder marked by extreme shyness and avoidance of social contact for fear of rejection | a disorder marked by unstable moods, relationships and self-image, with impulsive behavior
psychodynamic therapy :: therapy that uses sensors to teach a person to slow the heartbeat | therapy that sets the past aside and deals only with present habits
person-centered therapy :: humanistic therapy in which the therapist interprets the client's dreams and resistance to uncover hidden conflicts | directive therapy in which the therapist assigns homework and corrects the client's errors in thinking
active listening :: giving advice and solutions as soon as a problem is described | interpreting the hidden meaning of what a person says
systematic desensitization :: a behavior therapy that exposes a person all at once to the most feared stimulus | a behavior therapy that rewards a person with tokens for approaching a feared object
aversion therapy :: a behavior therapy that lets a client watch another person touch a feared object | a behavior therapy that removes rewards for an unwanted behavior
token economy :: a behavior therapy in which each unwanted behavior is followed by the loss of a privilege | a cognitive therapy in which clients keep a record of their thoughts and exchange it for feedback
cognitive therapy :: therapy that changes mood with light, sleep and exercise and leaves thinking alone | therapy that asks people to accept every thought they have as true
cognitive-behavioral therapy :: therapy that combines medication with the interpretation of dreams | therapy that changes behavior through rewards without addressing thoughts
antidepressant drugs :: medications, including lithium, used to level the extreme highs and lows of bipolar disorder | medications that slow central nervous system activity, used for short-term relief of anxiety and insomnia
antipsychotic drugs :: medications that are taken for short-term relief of everyday anxiety | medications that stimulate the nervous system to improve attention
group therapy :: treatment in which several therapists work together with a single client | treatment in which family members are seen separately to protect their privacy
placebo effect :: improvement that results from the active ingredient in a medication | improvement that happens naturally as time passes
"""))

WRONG["hug"] = concepts("""
absolute location :: the position of a place described by its distance and direction from a well-known landmark | the exact height of a place above sea level, given in meters or feet
relative location :: the position of a place given by its latitude and longitude | the physical features found at the place where a town stands
site :: the position of a settlement in relation to trade routes and other towns | the total area of land that a settlement and its suburbs cover
situation :: the physical features of the exact spot where a place stands, such as its soil, slope and water | the political status of a place, such as whether it is a capital, a colony or a free port
formal region :: an area served by a single city's transport and media | an area that people identify by reputation alone
functional region :: an area in which everyone shares one language, climate or crop | an area whose limits exist only in the minds of the people who live there
perceptual region :: an area defined by an official boundary, such as a state or a county line | an area defined by the reach of a service, such as a newspaper's delivery zone
choropleth map :: a map that uses dots to show where each occurrence of something is located | a map that uses lines to connect places that share the same value
map scale :: the relationship between the size of a symbol on a map and the quantity that it represents | the level of detail at which a region is divided into states, counties and towns
distance decay :: the strengthening of interaction between places as the distance between them increases | the gradual loss of a culture's traits as its people move away from their homeland
time-space compression :: the growing difficulty of travel between places as cities become larger and more congested | the tendency of people to settle closer together as transport and communication improve
environmental determinism :: the belief that people can overcome any limit set by the environment | the belief that the environment offers choices among which societies decide
arithmetic density :: the total number of people divided by the area of farmland | the number of farmers divided by the area of arable land
physiological density :: the number of people per unit of total land | the number of farmers per unit of arable land
crude birth rate :: the number of live births in a year per 1,000 women | the number of infant deaths per 1,000 live births
total fertility rate :: the average number of children born each year for every 1,000 people | the number of children per woman needed to keep a population the same size
rate of natural increase :: the percentage by which a population grows in a year once migration is added in | the number of years a population will take to double at its current rate
demographic transition model :: a model of how people move from the countryside to cities | a model of how the main causes of death change as a country develops
population pyramid :: a graph showing how a population has grown over time | a map showing where a country's people are concentrated
dependency ratio :: the number of people without jobs compared with the number who are in paid employment | the number of children under five compared with the number of people aged over sixty-five
Malthusian theory :: the argument that food supply grows faster than population, ending famine | the argument that population growth spurs the inventions needed to feed more people
pronatalist policy :: a government program that limits the number of children per family | a government program that encourages people to move to rural areas
antinatalist policy :: a government program that pays families a bonus for each new child | a government program that restricts immigration from other countries
carrying capacity :: the largest population a country's government has planned to allow | the number of people an area's farms currently feed
push factor :: a condition that draws people toward a new place | an obstacle that stops people on the way
pull factor :: a condition that drives people from their home | a law that limits who may enter a country
intervening obstacle :: an attraction along the route that leads a migrant to settle there | a condition at the origin that makes people want to leave
chain migration :: movement in which whole villages are relocated together by order of a government | movement in which migrants return each year to their homes after a season of work elsewhere
step migration :: migration within a country from region to region | migration that is reversed by a return home
forced migration :: movement in which people choose to seek better jobs | movement that takes place each season with the herds
refugee :: a person who moves to another country by choice in search of higher wages | a person who has applied for protection in another country and awaits a decision
internally displaced person :: a person who moves within a country to take a better-paid job | a person who is denied citizenship by every country
guest worker :: a migrant who settles permanently and becomes a citizen | a worker who commutes daily across a nearby border
remittances :: taxes paid by migrants to the host country | wages earned by guest workers abroad
brain drain :: the arrival of skilled workers recruited from abroad | the loss of unskilled workers to seasonal farm labor
transhumance :: the permanent movement of farmers from villages to cities | the shifting of fields every few years as the soil is exhausted
cultural landscape :: the natural features of a place before people arrive | the beliefs and values that a group holds
sequent occupance :: the idea that the latest society erases all traces of earlier ones | the idea that a place's culture is fixed by its physical environment
relocation diffusion :: the spread of a trait through mass media alone | the spread of a trait outward from a city to its suburbs
contagious diffusion :: the spread of a trait from important people or cities down to others | the spread of a trait carried by migrants to a distant place
hierarchical diffusion :: the spread of a trait evenly outward through direct contact between neighbors | the spread of a trait when people who hold it move to a new region
stimulus diffusion :: the spread of a trait in exactly the same form to every place it reaches | the spread of a trait that weakens and then disappears as distance grows
acculturation :: the complete replacement of one's culture by that of another group | the blending of two cultures into a new one unlike either
assimilation :: the process by which two groups exchange a few traits while each remains fully distinct | the process by which a minority group preserves its culture by living apart from others
syncretism :: the rejection of outside influences to keep a tradition unchanged | the replacement of a local tradition by a global one
cultural relativism :: the belief that all cultures are becoming the same | the practice of ranking cultures from simple to advanced
ethnocentrism :: the practice of studying a culture by living among its people | the belief that every culture should be understood on its own terms
placelessness :: the strong attachment that people feel to a particular place | the lack of permanent settlements among nomads
language family :: a group of dialects spoken within a single country | a group of languages that have borrowed words from one another
dialect :: a separate language that speakers of the standard form cannot understand | a simplified language used for trade between two groups
lingua franca :: the official language that a government requires in its schools | a language that has no surviving native speakers
pidgin :: a secret vocabulary used by the members of one trade or social group, with no fixed grammar | an ancient language preserved only in religious texts and ceremonies, with no native speakers
creole :: a language imposed by a colonial power and spoken without change by the colonized people | a regional accent of a language that develops when its speakers are isolated by mountains or seas
universalizing religion :: a religion practiced by every person in a country | a religion that rejects all rituals and places
ethnic religion :: a religion that actively seeks converts among all peoples and has spread across the world | a religion that has no sacred places and is practiced in the same way in every country
pilgrimage :: a mission to convert other peoples | a migration to escape persecution
ethnic enclave :: a neighborhood where many ethnic groups live mixed together and lose their cultures | a rural region set aside by a government for the use of one indigenous people
ethnic cleansing :: the voluntary migration of a group to its homeland | the blending of ethnic groups through intermarriage
toponym :: a map symbol | a family name
secularism :: a policy that makes one religion the official faith of the state and its laws | a belief that sacred texts should be read literally and followed exactly
state :: a group of people who share a culture and identity but have no government or territory of their own | a territory that is governed by another country and has no control over its own affairs
nation :: a territory with borders and a government | a union of several countries under one treaty
nation-state :: a state that contains several nations, each with its own language and homeland | a state made up of one city and the land around it
stateless nation :: a state that has no single dominant nation | a nation spread across many continents
multinational state :: a company that operates in many states | a nation divided among several states
sovereignty :: a state's obligation to follow the decisions of international bodies | a people's sense of loyalty and attachment to their nation
superimposed boundary :: a boundary that follows a physical feature such as a river or mountain range | a boundary that divides the seabed between two neighboring coastal states
relic boundary :: a boundary that is heavily guarded and difficult to cross legally | a boundary that two states both claim and have never agreed upon
antecedent boundary :: a boundary imposed by a colonial power on its subjects | a boundary marked by walls after a long conflict
subsequent boundary :: a boundary drawn before people arrived in a region | a boundary that follows a line of latitude or longitude
gerrymandering :: redrawing electoral districts so that each has the same population | moving a country's capital to a more central location
exclusive economic zone :: the area up to 12 nautical miles from a coast over which a state has full sovereignty | the area of open ocean beyond any state's control, where all countries may fish and sail
""")

WRONG["hug"].update(concepts("""
unitary state :: a state in which regional governments hold most of the power | a state ruled by a single hereditary monarch
federal state :: a state in which all power is held by the central government and regions merely carry out its orders | a loose alliance of independent states that keep their sovereignty and may leave at will
devolution :: the transfer of power from regional governments to the central government | the surrender of some national powers to an international body
centripetal force :: something that isolates a state from others | something that pulls a region away from it
centrifugal force :: something that binds a state's regions closer | something that attracts migrants to a state
supranational organization :: an association of regions inside a state that seek independence | a company that operates in many countries at once
balkanization :: the union of several small states into one larger federation | the takeover of a weak state by a stronger neighbor
irredentism :: a region's demand to leave its state and become independent | a state's policy of settling its own people in territory it has conquered
colonialism :: the practice of a state influencing weaker countries through trade and loans without settling them | the practice of a state granting independence to its overseas territories
neocolonialism :: the use of military conquest and settlement by powerful states to rule other territories directly | the use of international law by weaker states to recover territory and resources lost under colonial rule
choke point :: a wide stretch of open ocean beyond any state's control | a border crossing where two states check travelers
shatterbelt :: a region of stable borders protected by neutral treaties | a narrow strip of land linking a state to the sea
subsistence agriculture :: farming in which families sell most of what they grow | farming carried out by large companies for export
commercial agriculture :: farming in which families eat nearly all they produce | farming on land cleared and then left to regrow
intensive agriculture :: farming that depends entirely on rainfall and uses no fertilizer or machinery | farming of a single crop on plantations in tropical regions for export
extensive agriculture :: farming that grows several crops in the same field each year | farming under glass or in heated buildings year-round
shifting cultivation :: farming in which different crops are grown in a fixed order on the same permanent fields | farming in which herders move livestock between summer and winter pastures
plantation agriculture :: small-scale farming of mixed food crops for the family's own use | large-scale grazing of cattle on dry grasslands for meat
Green Revolution :: the first domestication of plants and animals, which allowed people to settle in permanent villages | the movement toward organic farming without chemical fertilizers or pesticides in wealthy countries
von Thünen model :: a model in which a city's land uses form rings around a central business district as the city grows | a model in which settlements of different sizes are spaced evenly according to the services they offer
agribusiness :: small family farming that sells its produce directly at local markets | government ownership of all farmland and the planning of what is grown
desertification :: the clearing of forest to make room for farms and pasture | the buildup of salt in soil from repeated irrigation
metes and bounds :: a survey system that divides land into long narrow strips running back from a river or road | a survey system that numbers every parcel on a regular grid of square-mile sections
township and range :: a survey system that follows streams, trees and other landmarks | a system of sharing village fields among families
central business district :: the ring of new housing at the outer edge of a city | the industrial zone beside a city's port or rail yards
concentric zone model :: a model in which a city grows in wedges along its main roads | a model in which a city has no single center at all
sector model :: a model in which land uses form complete rings around the center, each farther from the core | a model in which a city grows around many separate business centers of equal importance
multiple nuclei model :: a model in which a city grows evenly outward from one center | a model in which the wealthy live along a spine from the center
central place theory :: a theory that explains where a factory locates by its costs of transport, labor and clustering | a theory that explains the rings of farming around a market by transport cost and land rent
primate city :: a city that is about half the size of its country's largest and follows the expected pattern of city sizes | a city that is a center of global finance and trade, whatever its rank within its own country
rank-size rule :: the pattern in which one city is many times larger than all the others in its country | the rule that a city's land values fall steadily with distance from its center
gentrification :: the decline of a neighborhood as wealthier residents leave for the suburbs and buildings are abandoned | the building of new low-cost public housing in a neighborhood to keep rents affordable for residents
suburbanization :: the movement of people from rural areas into the central city | the return of wealthier residents to inner-city neighborhoods
urban sprawl :: the dense, walkable growth of a city along its transit lines | the decline in a city's population as industry closes
redlining :: the practice of persuading owners to sell cheaply by stirring fears about new neighbors | the practice of setting aside neighborhoods for single-family houses on large lots
edge city :: a residential suburb with few jobs, whose residents commute to the central city | an informal settlement of self-built housing on the fringe of a city
gross domestic product :: the total income earned by a country's citizens wherever they live | the value of a country's exports minus the value of its imports
Human Development Index :: a measure of the income gap between a country's rich and poor | a measure based on a country's total output alone
Gender Inequality Index :: a measure of the share of a country's wealth held by its richest citizens | a measure of the number of women compared with men in a country's population
Rostow's stages of growth :: a model in which countries are locked into core and periphery roles and cannot all develop in the same way | a model in which birth and death rates fall in a set order as a country moves from farming to industry
dependency theory :: the argument that poor countries will become rich by following the same path as today's rich ones | the argument that countries prosper by specializing in whatever they produce most cheaply
world-systems theory :: a theory that every country passes through the same five stages of economic growth | a theory that explains the location of factories by the weight of their inputs
microfinance :: large loans from international banks to the governments of poor countries | grants of food and medicine during emergencies
fair trade :: a system that removes all tariffs and quotas so that goods move freely between countries | a system in which governments set high tariffs to protect their own farmers from foreign competition
sustainable development :: development that maximizes present income by using resources as quickly as markets will buy them | development that halts all economic growth in order to return the environment to its natural state
ecotourism :: travel to large resorts that are owned by international companies | travel to cities to visit museums and historic buildings
informal economy :: economic activity carried out by government-owned companies | economic activity in services rather than farming or manufacturing
commodity dependence :: reliance of a country on imported manufactured goods | reliance of a country on tourism for most of its income
primary sector :: the part of the economy that processes raw materials | the part of the economy that sells goods to consumers
secondary sector :: the part of the economy that grows crops | the part of the economy that manages information
tertiary sector :: the part of the economy that mines minerals | the part of the economy that builds machinery
quaternary sector :: the part of the economy that transports and sells goods | the part of the economy made up of top executives
least-cost theory :: Weber's theory that a factory locates wherever its sales will be highest, whatever its costs | Christaller's theory that settlements are spaced according to the services they provide
bulk-reducing industry :: an industry whose product spoils quickly, so it locates close to the people who buy it | an industry that needs little transport, so it can locate wherever labor is cheapest
bulk-gaining industry :: an industry that depends on cheap electricity, so it locates near power plants | an industry whose inputs come from abroad, so it locates at a port
agglomeration :: the spreading out of firms to avoid competing for the same customers | the merging of many firms into a single large corporation
outsourcing :: moving a company's headquarters to a lower-tax country | bringing work back inside a company that once hired it out
special economic zone :: an area where a government bans foreign firms to protect local industry | an area set aside for farming where factories may not be built
comparative advantage :: the ability to produce more of every good than any other country, which removes the need for trade | the ability to sell a good abroad for less than it costs to make, with the help of government subsidies
deindustrialization :: the growth of factory jobs in a developing region | the movement of offices out of a city center
"""))

WRONG["gov"] = concepts("""
natural rights :: rights that a government grants to its citizens by law and may change or withdraw by passing a new law | rights that belong only to citizens who own property and pay taxes, which a government must protect
popular sovereignty :: the principle that a monarch's authority comes from God | the principle that the national government is supreme over the states
social contract :: the idea that people keep all their natural freedoms and owe no obedience to any government they form | the idea that rulers receive their power by inheritance and that subjects owe them loyalty in return for order
limited government :: the principle that government may do anything the Constitution does not specifically forbid | the principle that the national government has fewer powers than the governments of the states
republicanism :: the principle that citizens vote directly on every law | the principle that power belongs to the states rather than the people
participatory democracy :: a model of democracy in which citizens elect leaders and then leave every decision to them until the next election | a model of democracy in which every citizen is required by law to hold public office for a time
pluralist democracy :: a model of democracy in which the majority's view becomes law and smaller groups have little say | a model of democracy in which many small parties share seats in proportion to their votes
elite democracy :: a model of democracy in which only citizens who pass a test of knowledge are allowed by law to vote | a model of democracy in which the upper house is filled by families who inherit their seats
Federalist No. 10 :: the essay arguing that a small republic controls the dangers of faction better than a large one | the essay arguing that a strong single executive is needed for good government
Brutus No. 1 :: the Anti-Federalist essay arguing that a large republic is safe so long as a bill of rights is added | the Anti-Federalist essay arguing that the national government would be too weak to defend the states
Federalist No. 51 :: the essay arguing that the judiciary is the weakest branch and needs life tenure | the essay arguing that the executive must be stronger than the legislature so that it can control the government
Articles of Confederation :: the first national framework, which created a strong president and federal courts | the document that listed the colonies' grievances and declared their independence
separation of powers :: the rule that each branch must approve the actions of the other two before they take effect | the rule that no person may serve in Congress or as president for more than a fixed number of terms
checks and balances :: the rule that each branch must do its own work without any part in the work of the others | the requirement that both major parties be represented in every branch
federalism :: the right of each state to ignore any national law that its legislature rejects | the concentration of all governing power in one central government
enumerated powers :: powers that are not listed but are needed to carry out listed ones | powers that the Constitution denies to the national government
reserved powers :: powers that the national government holds back for use in an emergency | powers that belong to the president in wartime
concurrent powers :: powers denied to both levels of government | powers that states hold but the nation lacks
necessary and proper clause :: the clause that reserves to the states all powers not given to Congress | the clause that requires states to honor one another's laws and court rulings
supremacy clause :: the clause that gives Congress the final say when it disagrees with the president or the courts | the clause that gives states the final say when laws conflict
commerce clause :: the clause that gives Congress power to tax and to borrow money | the clause that bars states from making treaties with other nations
categorical grant :: federal money paid to a state only in years when its own tax revenue falls | a federal loan that a state must repay with interest
block grant :: federal money that a state receives only if it raises the same sum from its own taxes | federal money paid directly to individual citizens
unfunded mandate :: a federal grant that states may accept or refuse without any penalty | a state law that the federal government must pay to carry out
McCulloch v. Maryland :: the decision that established the Supreme Court's power to strike down acts of Congress | the decision that let states tax federal agencies operating within their borders
United States v. Lopez :: the decision that expanded Congress's commerce power to cover any activity that might affect the economy | the decision that struck down a state law because it conflicted with a federal law regulating guns
filibuster :: a tactic in the House of limiting debate so that a bill passes quickly | a vote by the Senate to reject a presidential nominee
cloture :: a vote to send a bill back to committee | a simple-majority vote to begin debate
standing committee :: a temporary committee formed to investigate one particular problem | a committee of party leaders that assigns members to other committees
conference committee :: a temporary committee of one chamber created to investigate a particular issue and report its findings | a permanent committee of both chambers that oversees an area such as taxation but does not write bills
House Rules Committee :: the committee that writes all tax bills | the committee that investigates members accused of misconduct
discharge petition :: a petition signed by voters to remove a member of Congress from office | a motion in the Senate to end debate and move to a vote
pork-barrel legislation :: spending that is required by existing law, such as Social Security | a bill with unrelated amendments attached to help it pass
logrolling :: changing one's vote on a bill after pressure from party leaders | attaching an unrelated amendment to a bill that is sure to pass
trustee model :: the view that a representative should follow the party's leaders on every vote, whatever voters think | the view that a representative should act as constituents wish on some issues and use judgment on others
delegate model :: the view that a representative should vote as party leaders ask, so that the party keeps its promises | the view that a representative should support any president of the same party
oversight :: presidential review of bills before they are signed into law | judicial review of whether a law is constitutional
power of the purse :: the president's authority to refuse to spend money | the Treasury's authority to print currency
Baker v. Carr :: the decision that federal courts may not hear disputes over how legislative districts are drawn, since they are political | the decision that states may set limits on the number of terms their members of Congress serve
Shaw v. Reno :: the decision that legislative districts must be roughly equal in population | the decision that race may never be considered at all when districts are drawn
veto :: the president's formal rejection of a bill, which Congress cannot override under any circumstances | the president's power to cancel individual spending items in a bill while signing the rest into law
pocket veto :: the president's rejection of one part of a bill while signing the rest into law | the president's approval of a bill by leaving it unsigned for ten days while Congress is in session
executive order :: a presidential directive that must be approved by two-thirds of the Senate | a law passed by Congress that the president must carry out
executive agreement :: a formal treaty that takes effect only after two-thirds of the Senate votes to ratify it | an agreement between the president and congressional leaders on the federal budget
signing statement :: a president's written explanation of why a bill is being returned to Congress unsigned | a president's order directing agencies how to act, issued without any action by Congress
bully pulpit :: the president's power to pardon federal offenses | the president's role as commander of the armed forces
Federalist No. 70 :: the essay arguing for a weak plural executive | the essay arguing for lifetime terms for judges
War Powers Resolution :: the 1973 law giving the president unlimited authority to use military force without consulting Congress | the 1964 resolution authorizing the president to take all necessary measures in Southeast Asia
rule making :: the process by which Congress writes the laws that agencies must follow | the process by which courts decide whether a regulation is constitutional
bureaucratic discretion :: the power of Congress to cut the budgets of agencies it disapproves of | the requirement that agencies follow the exact wording of every law
iron triangle :: the system by which the three branches of government check one another's powers | the loose network of experts, journalists and officials who debate an issue
merit system :: hiring government workers as a reward for supporting the winning party | electing the heads of executive agencies by popular vote
judicial review :: the power of Congress to change the number of justices on the Court | the power of higher courts to rehear the facts of any trial
Marbury v. Madison :: the 1819 decision that upheld the national bank | the 1803 decision that upheld state nullification
Federalist No. 78 :: the essay arguing that the executive must be a single person so that government can act with energy and be held accountable | the essay arguing that judges should be elected for short terms so that they remain answerable to the voters
stare decisis :: the practice of overturning rulings when the Court's membership changes | the power to refuse to hear a case
precedent :: a law passed by Congress that overrides a court's ruling | a written argument submitted by someone not party to a case
judicial activism :: the view that judges should interpret the Constitution only by its meaning when it was written | the view that judges should be chosen by election rather than by appointment
judicial restraint :: the view that courts should set policy whenever the elected branches fail to act | the view that courts may not review acts of the president
original jurisdiction :: the authority to hear only cases that involve the federal government or its officials | the authority to interpret the Constitution's original meaning
appellate jurisdiction :: the authority of a court to hold a second trial, with a new jury, when the loser asks for one | the authority of a court to advise Congress on bills
writ of certiorari :: an order requiring that a prisoner be brought before a judge | a brief filed by an outside group in support of one side
life tenure :: the provision that judges serve one long fixed term | the provision that judges may be removed by the president
majority opinion :: a statement by a judge who agrees with the outcome but for different reasons | a statement by judges who disagree with the outcome
establishment clause :: the First Amendment clause that requires government to support all religions equally with public funds | the clause that bars any religious test for holding federal office
free exercise clause :: the First Amendment clause that protects the right to gather peacefully | the clause that lets religious groups ignore any law that conflicts with their beliefs
Engel v. Vitale :: the decision that public schools may open the day with a prayer as long as it names no religion | the decision that public schools may not teach about religion in any class
Wisconsin v. Yoder :: the decision that states may require all children to attend school until sixteen regardless of religious objections | the decision that public funds may not be used to pay for the transport of students to religious schools
symbolic speech :: spoken words that directly urge others to break the law at once | written statements that damage a person's reputation
Tinker v. Des Moines :: the decision that school officials may censor student newspapers that are produced as part of a class | the decision that students have no free speech rights at school because officials act in place of parents
prior restraint :: punishment of a publisher after a false story appears | a rule limiting the time and place of protests
New York Times Co. v. United States :: the decision that public officials must prove actual malice to win a libel suit | the decision that the government may stop publication of any classified document
Schenck v. United States :: the decision that burning a draft card is protected symbolic speech | the decision that speech is protected unless it incites imminent lawless action
selective incorporation :: the process by which Congress has extended the protections of the Bill of Rights to the states by passing civil rights laws | the doctrine that the entire Bill of Rights applied to the states from the moment the Fourteenth Amendment was ratified
exclusionary rule :: the rule that suspects must be told of their rights | the rule that a person may not be tried twice
Gideon v. Wainwright :: the decision that police must inform suspects of their rights before questioning them in custody | the decision that illegally seized evidence may not be used in state criminal trials
McDonald v. Chicago :: the decision that the Second Amendment protects an individual right in federal enclaves | the decision that states may ban handguns because the Second Amendment limits only Congress
equal protection clause :: the Fifth Amendment clause that requires the federal government to pay for property it takes | the Fourteenth Amendment clause that makes everyone born in the United States a citizen
due process clause :: the clause that guarantees a speedy and public trial by jury in criminal cases | the clause that bars government from punishing an act that was legal when committed
Brown v. Board of Education :: the decision that upheld separate facilities so long as they were equal | the decision that ordered busing to integrate schools
Civil Rights Act of 1964 :: the law that banned discrimination in the sale and rental of housing | the amendment that abolished poll taxes in federal elections
Voting Rights Act of 1965 :: the law that moved control of all state and local elections to a single federal agency | the constitutional amendment that barred the states from denying the right to vote on account of race or color
Title IX :: the section of the 1964 law that bans job discrimination on the basis of race and sex | the 1990 law that bans discrimination against people with disabilities
Letter from Birmingham Jail :: the speech in which Martin Luther King Jr. described his dream of racial equality at the Lincoln Memorial | the document in which civil rights leaders urged patience and asked protesters to wait for the courts
civil disobedience :: the use of violence to resist a government considered illegitimate | the refusal to vote in protest at the candidates on offer
affirmative action :: policies that forbid any consideration of race or sex in hiring | laws that punish employers who discriminate
de jure segregation :: separation of groups that is found only in private clubs and businesses | separation of groups that courts have ordered ended
de facto segregation :: separation of groups that a state law permits but does not require | separation of groups that ended when the courts struck down segregation laws
Nineteenth Amendment :: the amendment that provided for the direct election of senators | the amendment that guaranteed equal pay for women
political socialization :: the process by which parties choose their candidates | the movement of voters from one party to another
liberal ideology :: the belief that government should leave the economy alone but enforce traditional values in personal life | the belief that the government should own the major industries and plan the economy in place of private markets
conservative ideology :: the belief that the president should have more power than Congress in both foreign and domestic policy | the belief that laws, taxes and customs should stay exactly as they are, whatever the voters in any state decide
libertarian ideology :: the belief that the majority, acting through government, may decide both how people trade and how they live | the belief that government should be run by experts who stand apart from party politics
Keynesian economics :: the view that government should balance its budget every year, even in a recession | the view that controlling the money supply is the key to a stable economy
supply-side economics :: the view that the central bank should create more money whenever output falls | the view that higher taxes on the wealthy speed economic growth
fiscal policy :: the government's rules on what businesses may produce and sell | the government's agreements on tariffs with other countries
monetary policy :: the regulation of banks' lending practices by state governments | the setting of the minimum wage and price controls by federal agencies
random sample :: a sample made up of the people who choose to respond to a survey | a sample chosen to include only likely voters
sampling error :: the mistake made when a poll's questions are worded in a way that pushes respondents toward an answer | the difference between what people tell pollsters they will do and what they actually do on election day
tracking poll :: a poll taken once, just after an election | a poll designed to spread negative claims
exit poll :: a survey of voters taken a week before an election | a survey of people who chose not to vote
rational-choice voting :: voting only after studying every candidate's record and qualifications in detail | voting on the basis of a candidate's personality
retrospective voting :: voting on the basis of one's parents' party loyalty | voting on the basis of advice from interest groups
prospective voting :: voting on the basis of which candidate leads in the polls | voting on the basis of one's long-standing party identification
straight-ticket voting :: voting for candidates of different parties on one ballot | voting only in presidential elections
political efficacy :: a citizen's knowledge of how government works | a citizen's loyalty to one political party
voter turnout :: the share of citizens registered to vote | the change in a party's share of the vote from one election to the next
Fifteenth Amendment :: the amendment that gave women the right to vote | the amendment that abolished slavery
Twenty-Sixth Amendment :: the amendment that gave the vote to everyone in the armed forces, whatever their age | the amendment that limited presidents to two terms
Twenty-Fourth Amendment :: the amendment that banned literacy tests as a condition of voting | the amendment that gave electoral votes to the District of Columbia
linkage institution :: an agency that carries out federal law | a court that settles disputes between states
voter registration :: the requirement that citizens show identification at the polls | the requirement that citizens vote or pay a fine
political party :: an organization that seeks to influence policy without running candidates | a committee that raises money for candidates
closed primary :: a primary election held in private, with the results announced at the party's convention | a general election between two parties' nominees
open primary :: a primary election in which any citizen may run, whether or not a party approves | a single primary in which all candidates appear on one ballot and the top two advance, whatever their party
caucus :: a statewide election held by secret ballot | a convention at which a party adopts its platform
Electoral College :: the body that counts the national popular vote | the group of party leaders who pick nominees
winner-take-all :: the rule by which a state's electoral votes are divided in proportion to each candidate's share of the vote | the rule by which the candidate with the most votes nationwide wins the presidency
incumbency advantage :: the edge that challengers gain from voter anger | the boost a party gets from a popular president
political action committee :: a government agency that enforces the laws on campaign finance | a party committee that writes the platform at the national convention
super PAC :: a committee formed by a political party to coordinate spending with its candidates in a general election | a federal program that gives public money to presidential candidates who agree to limit their spending
Citizens United v. FEC :: the decision that limits on contributions to candidates are constitutional | the decision that corporations may give unlimited money directly to candidates
free-rider problem :: the tendency of groups to form around narrow economic interests | the tendency of members to leave a group once it has won its goals
lobbying :: attempts to win office by campaigning | contributions made to candidates' campaigns
horse-race journalism :: news coverage that investigates wrongdoing by officials | news coverage that favors one party's point of view
Declaration of Independence :: the 1787 document that set up the three branches of the national government | the 1777 document that joined the states in a loose league with a weak Congress
Gettysburg Address :: Lincoln's 1863 order that declared enslaved people in the rebelling states to be free | Lincoln's 1865 speech that called for reunion "with malice toward none" as the war ended
Federalist No. 39 :: the essay arguing that only a large republic can keep any single faction from taking control | the essay arguing that the Constitution would erase the states and set up one consolidated government
Emancipation Proclamation :: the 1865 amendment to the Constitution that abolished slavery throughout the United States | Lincoln's 1863 speech at a battlefield cemetery on equality and government by the people
free enterprise :: an economic system in which the government owns the largest industries and sets most prices | an economic system in which government spending is raised and lowered to steady the business cycle
The Wealth of Nations :: John Maynard Keynes's 1936 book arguing that government should spend more when the economy slumps | Adam Smith's 1776 book arguing that a nation grows rich by limiting imports and storing up gold
""")

WRONG["bio"] = concepts("""
hydrogen bond :: a strong bond formed when two atoms share a pair of electrons equally within the same molecule | an attraction between a positive ion and a negative ion formed when one atom transfers electrons to another
cohesion :: the attraction of water molecules to other surfaces | the tendency of water to dissolve polar substances
high specific heat :: the large amount of heat that water must absorb in order to change from a liquid into a gas | the tendency of water to become less dense as it freezes, so that ice floats on liquid water
dehydration synthesis :: a reaction that splits a molecule in two by adding a molecule of water | a reaction that joins two molecules by adding a molecule of oxygen
hydrolysis :: a reaction that joins two molecules and releases water | a reaction that removes hydrogen atoms from a molecule
carbohydrate :: a molecule built from amino acids, used to speed reactions | a molecule built from nucleotides, used to store information
lipid :: a polar molecule built from chains of sugars, such as starch | a molecule built from amino acids that repels water
protein :: a polymer of nucleotides whose sequence stores hereditary information | a polymer of sugars whose branching determines its function
nucleic acid :: a polymer of amino acids that speeds up chemical reactions in cells | a polymer of fatty acids that forms the membranes around cells
denaturation :: the breaking of a protein's peptide bonds, releasing its amino acids one at a time | the folding of a newly made protein into its working shape with the help of other proteins
primary structure :: the coils and folds held by hydrogen bonds | the overall three-dimensional shape of a protein
tertiary structure :: the combination of two or more polypeptide chains into one working protein | the local coils and pleats of a polypeptide, held by hydrogen bonds along its backbone
ribosome :: the structure that copies DNA before a cell divides | the structure that breaks down worn-out proteins
rough endoplasmic reticulum :: a membrane network without ribosomes that makes lipids and detoxifies drugs and poisons | a membrane network inside chloroplasts where the light reactions of photosynthesis take place
Golgi apparatus :: the organelle that assembles amino acids into polypeptides | the organelle that digests worn-out cell parts with enzymes
lysosome :: a membrane-bound sac that stores water | a membrane-bound sac that makes lipids
mitochondrion :: the organelle where light energy is converted into chemical energy | the organelle where glucose is first split into two molecules of pyruvate
chloroplast :: the organelle where cellular respiration occurs | the organelle where plant cells store starch only
central vacuole :: a large sac in animal cells that pumps out excess water to keep the cell from bursting | a large sac in plant cells that captures light energy and stores it as sugar
cell wall :: a flexible layer of lipids and proteins that surrounds every cell | a rigid layer inside the plasma membrane of animal cells
endosymbiosis :: the theory that the nucleus and endoplasmic reticulum formed when the plasma membrane of an ancestral cell folded inward | the theory that all eukaryotic organelles arose when several bacteria fused into a single large cell at the same time
surface area-to-volume ratio :: the relationship that lets cells grow without limit, because membrane area increases faster than volume as a cell enlarges | the relationship between the number of organelles in a cell and the amount of energy that the cell is able to produce
cytoskeleton :: a network of membranes that makes proteins and lipids and carries them through the cell | a rigid layer of cellulose that surrounds a plant cell and gives it a fixed shape
nucleus :: the region of a prokaryotic cell where its DNA is found | the organelle that makes most of a cell's ATP
phospholipid bilayer :: the double layer of lipids, with hydrophobic heads outward and hydrophilic tails inward, that forms a membrane | the single layer of proteins, joined by carbohydrate chains, that forms the rigid outer boundary of a cell
selective permeability :: the property of a membrane that lets every substance cross at the same rate | the property of a membrane that blocks all substances unless energy is used
simple diffusion :: the movement of molecules from lower to higher concentration directly across a membrane, using energy | the movement of molecules from higher to lower concentration through a pump that uses ATP
facilitated diffusion :: the movement of molecules against their concentration gradient through a membrane protein, using ATP | the movement of molecules down their concentration gradient directly through the lipid bilayer, with no protein
osmosis :: the diffusion of solutes across a selectively permeable membrane | the active pumping of water across a membrane using ATP
active transport :: the movement of a substance down its concentration gradient, without energy | the movement of water toward a region of higher solute concentration
endocytosis :: the process by which a cell takes in small ions one at a time through channel proteins | the process by which a cell divides its cytoplasm by pinching its membrane inward
exocytosis :: the process by which a cell engulfs a large particle by wrapping its membrane around it | the process by which a cell pumps ions out through a carrier protein using energy from ATP
aquaporin :: a carrier protein that pumps water against its gradient using ATP | a channel protein that allows sodium ions to cross a membrane
sodium-potassium pump :: a protein that uses ATP to move sodium ions into a cell and potassium ions out | a channel that lets sodium and potassium ions diffuse freely without energy
activation energy :: the energy released when a reaction ends | the energy stored in the bonds of the products
active site :: the region of an enzyme where an inhibitor binds to change its shape | the region of a substrate that is altered
substrate :: the substance an enzyme produces | a molecule that blocks an enzyme
induced fit :: the exact, rigid match between an enzyme and its substrate, with no change in shape as they bind | the permanent change in an enzyme's shape after a reaction, which prevents it from being used again
competitive inhibitor :: a molecule that speeds a reaction by binding to an enzyme's active site along with the substrate | a molecule that slows a reaction by breaking down the substrate before the enzyme can reach it
noncompetitive inhibitor :: a molecule that slows a reaction by binding to the substrate and changing the shape of the substrate | a molecule that speeds a reaction by binding to an enzyme away from the active site and improving its fit
allosteric regulation :: the control of an enzyme by changing the amount of substrate available to it | the control of an enzyme by a molecule that binds permanently in its active site
feedback inhibition :: the speeding of a pathway by its own end product | the blocking of an enzyme by a competing substrate
cofactor :: a protein that carries a substrate to an enzyme and releases it once the reaction is complete | a molecule that binds an enzyme's active site and permanently prevents it from working
optimum pH :: the pH at which an enzyme denatures | the pH of pure water at 25 °C
light reactions :: the stage of photosynthesis in which light energy is used directly to join carbon dioxide molecules into glucose | the stage of cellular respiration in which light is released as electrons pass down a transport chain
Calvin cycle :: the stage of photosynthesis in which water is split and oxygen is released using light | the stage of cellular respiration in which acetyl groups are oxidized to carbon dioxide
glycolysis :: the splitting of glucose into carbon dioxide and water in the mitochondrion | the joining of two pyruvate molecules to form glucose in the cytoplasm
Krebs cycle :: the cycle in the chloroplast stroma that uses carbon dioxide to build sugar, consuming ATP and NADPH | the pathway in the cytoplasm that splits glucose into two molecules of pyruvate without using oxygen
electron transport chain :: a series of enzymes in the cytoplasm that split glucose and pass its carbon atoms along | a series of membrane proteins that pump electrons across the membrane and pass protons along
chemiosmosis :: the production of ATP by direct transfer of a phosphate from a substrate | the movement of water across a membrane toward higher solute concentration
fermentation :: a pathway that makes large amounts of ATP by using oxygen as an acceptor | a pathway that breaks down fats for energy when glucose is unavailable
final electron acceptor :: the molecule that donates electrons at the start of an electron transport chain | the enzyme that makes ATP as protons flow through it
photolysis :: the splitting of glucose by enzymes during glycolysis | the release of light by excited chlorophyll
carbon fixation :: the release of carbon dioxide from an organic molecule | the conversion of nitrogen gas into ammonia
ligand :: a membrane protein that binds a signaling molecule | an enzyme that adds phosphate groups to proteins
reception :: the last stage of cell signaling, in which the cell carries out its response | the stage of cell signaling in which a receptor is broken down and recycled
signal transduction :: the binding of a signal molecule to a receptor on the cell surface | the final change in the cell's activity that a signal brings about
second messenger :: a signaling molecule from outside the cell that binds a surface receptor | a large protein that copies a signal into messenger RNA
phosphorylation cascade :: a series of protein phosphatases, each switching off the next by removing a phosphate | a series of second messengers, each binding directly to DNA to start transcription
negative feedback :: a response that prevents any signal from reaching a cell's receptors | a response that harms an organism by disrupting its internal balance
positive feedback :: a response that benefits the organism by restoring normal conditions | a response that keeps a variable constant by switching itself off
paracrine signaling :: signaling in which a cell responds to molecules it releases itself | signaling that requires direct contact between two cells' membranes
endocrine signaling :: signaling in which neurotransmitters cross a narrow gap to a neighboring cell | signaling in which molecules pass directly between cells through junctions
quorum sensing :: communication among bacteria that lets each cell act alone whatever the size of its population | the exchange of DNA between bacteria through a tube joining two cells
apoptosis :: uncontrolled cell death caused by injury | uncontrolled cell division without signals
""")

WRONG["bio"].update(concepts("""
interphase :: the part of the cell cycle in which chromosomes are pulled apart | the resting state in which a cell neither grows nor copies DNA
S phase :: the stage of interphase in which the cell grows before DNA copying | the stage of mitosis in which sister chromatids separate
prophase :: the stage of mitosis in which chromosomes decondense and nuclear envelopes re-form | the stage of interphase in which each chromosome is copied to form two chromatids
metaphase :: the stage of mitosis in which chromosomes first condense and become visible | the stage of mitosis in which chromatids arrive at opposite poles
anaphase :: the stage of mitosis in which homologous chromosomes pair up and exchange segments | the stage of mitosis in which two new nuclei form around the separated chromosomes
cytokinesis :: the division of the nucleus that produces two identical nuclei | the copying of the cytoplasm's organelles before mitosis
cell cycle checkpoint :: a stage at which the cycle speeds up regardless of DNA damage | a point at which chromosomes attach to the spindle
cyclin :: an enzyme that is present at a constant level and copies DNA during S phase | a protein fiber that pulls chromatids toward the poles of the cell
tumor suppressor gene :: a gene whose product speeds cell division when growth signals arrive | a gene that causes cancer only when two extra copies are inherited
proto-oncogene :: a mutated gene that has already lost the ability to affect cell division in any way | a viral gene that protects infected cells from dividing too quickly
crossing over :: the separation of sister chromatids to opposite poles during anaphase II of meiosis | the pairing of nonhomologous chromosomes during prophase of mitosis
independent assortment :: the random fusion of any sperm with any egg at fertilization, so that each offspring receives a unique set of chromosomes | the fixed orientation of homologous pairs in meiosis, so that all maternal chromosomes always enter the same gamete together
law of segregation :: Mendel's principle that a dominant allele always masks a recessive one in the heterozygote | Mendel's principle that the alleles of one gene blend to give offspring an intermediate trait
nondisjunction :: the breaking of a chromosome and loss of a segment | the exchange of segments between two chromosomes
incomplete dominance :: a pattern in which the heterozygote shows the phenotype of the dominant homozygote | a pattern in which a single gene affects several unrelated traits at the same time
codominance :: a pattern in which neither allele is expressed in the heterozygote | a pattern in which one gene masks the expression of a different gene
sex-linked trait :: a trait that appears in the body of only one sex | a trait controlled by genes in mitochondria
polygenic inheritance :: a pattern in which one gene has more than two alleles in the population, as with human blood groups | a pattern in which a single gene influences many different traits, producing a set of related symptoms
linked genes :: genes located on different chromosomes, which assort independently in meiosis | genes located on the X chromosome, which are expressed more often in males
test cross :: a cross between two individuals that are both heterozygous for a gene, which produces offspring in a 3 to 1 ratio of phenotypes | a cross between an individual of unknown genotype and a homozygous dominant individual, to reveal whether the first carries a recessive allele
semiconservative replication :: the copying of DNA so that one molecule keeps both old strands and the other is new | the copying of DNA so that every strand is a patchwork of old and new segments
DNA polymerase :: the enzyme that joins RNA nucleotides using a DNA template | the enzyme that seals gaps between DNA fragments
helicase :: the enzyme that lays down a short RNA primer to start a new strand | the enzyme that relieves twisting ahead of the fork by cutting DNA
transcription :: the synthesis of DNA from a DNA template | the synthesis of protein from mRNA
translation :: the synthesis of mRNA in the nucleus using the sequence of DNA | the copying of a polypeptide's sequence back into RNA
RNA splicing :: the removal of exons from a pre-mRNA and the joining of introns | the addition of a cap and a poly-A tail to a pre-mRNA
codon :: a sequence of three tRNA nucleotides that pairs with a matching sequence in mRNA | a sequence of DNA where RNA polymerase binds to begin transcription
point mutation :: the loss of a whole chromosome | a change in the number of chromosome sets
frameshift mutation :: the reversal of a stretch of DNA, so that its bases are read in the opposite order | an insertion or deletion of exactly three nucleotides, which adds or removes one amino acid
silent mutation :: a change in DNA that creates an early stop codon | a change in DNA that replaces one amino acid with another
operon :: a single eukaryotic gene with its own promoter and several enhancers | a segment of DNA that can move from one place in a genome to another
repressor :: a protein that binds DNA and increases transcription | an RNA that blocks a ribosome
transcription factor :: an enzyme that joins RNA nucleotides into a strand along a DNA template | a protein that binds mRNA and controls how quickly it is translated
epigenetic change :: a change in the DNA sequence that is passed to daughter cells | a change in gene expression that lasts only while a signal is present
cell differentiation :: the process by which cells become specialized by losing the genes they do not need | the process by which a specialized cell divides to make identical copies of itself
polymerase chain reaction :: a technique that cuts DNA wherever a particular short sequence occurs | a technique that determines the order of bases in DNA
gel electrophoresis :: a technique that copies a DNA segment many times with repeated heating | a technique that cuts DNA at specific sequences with enzymes
restriction enzyme :: an enzyme that joins DNA fragments | an enzyme that copies RNA into DNA
bacterial transformation :: the transfer of DNA by a virus | the transfer of DNA through a pilus
microRNA :: a small RNA molecule that carries an amino acid to the ribosome and pairs with a codon | a small RNA molecule that forms part of the ribosome and catalyzes peptide bond formation
natural selection :: the process in which individuals acquire useful traits during their lives and pass them to their offspring | the process in which humans choose which individuals breed in order to produce desired traits
genetic drift :: a change in allele frequencies caused by differences in survival and reproduction | a change in allele frequencies caused by migrants arriving from other populations
bottleneck effect :: the gain of genetic variation when two populations merge | the loss of genetic variation caused by selection against rare alleles
founder effect :: the change in allele frequencies when new mutations arise in a large population | the return of allele frequencies to their original values after migration
gene flow :: the random loss of alleles by chance | the origin of new alleles by mutation
directional selection :: selection that acts equally on all forms of a trait | selection by humans for a desired trait
stabilizing selection :: selection that favors rare phenotypes | selection that increases variation
disruptive selection :: selection that favors the heterozygote over both homozygotes | selection that acts only on traits used in attracting mates
allopatric speciation :: the formation of new species when two existing species interbreed and their hybrids replace them | the merging of two species into one after a geographic barrier between them is removed
sympatric speciation :: the formation of new species on separate islands | the extinction of a species that shares its range
homologous structures :: features in different species that perform the same function but evolved independently | features that have lost their original function and are reduced in size in a species
convergent evolution :: the evolution of many different species from one ancestor as they adapt to different environments | the evolution of two species in response to each other, as with a flower and its pollinator
exponential growth :: population growth by a constant number each year, producing a straight line | population growth that rises and falls in regular cycles around a fixed level
logistic growth :: population growth that speeds up as the population nears its carrying capacity, producing a J-shaped curve | population growth that overshoots its carrying capacity and then crashes to zero, producing a single sharp peak
carrying capacity :: the fastest rate at which a population can grow | the smallest population that can survive
density-dependent factor :: a limiting factor whose effect grows weaker as population density rises | a resource that becomes more plentiful as a population grows
density-independent factor :: a limiting factor that affects only very small populations | a limiting factor caused by competition among members of a species
mutualism :: an interaction in which both species are harmed | an interaction in which one eats the other
commensalism :: an interaction in which neither species is affected by the other | an interaction in which two species compete for the same food
parasitism :: an interaction in which one species kills and eats another, removing the prey from the population at once | an interaction in which two species each lose resources because they use the same limited food supply
keystone species :: a species that is the most abundant in its community and makes up most of its biomass | a species whose presence shows that an ecosystem has been damaged by pollution
trophic cascade :: the loss of about ninety percent of the available energy at each step from one level of a food web to the next | the buildup of a toxin to higher concentrations in organisms at each higher level of a food chain
primary productivity :: the rate at which consumers convert food into new body tissue | the total mass of living organisms in an ecosystem
invasive species :: a species found naturally in only one small area | a species that is the first to colonize bare rock after a disturbance
"""))

WRONG["stat"] = concepts("""
simple random sample :: a sample chosen so that every individual, but not every group, has the same chance of selection | a sample chosen by taking the first individuals who happen to be available on the day
stratified random sample :: a sample made by dividing the population into similar groups and letting volunteers from each group take part | a sample made by choosing individuals until fixed quotas for each type of person have been filled by the interviewer
cluster sample :: a sample made by choosing the groups that are nearest and including a few people from each | a sample made by letting whole groups volunteer and then surveying every member of them
systematic sample :: a sample made by choosing every individual with a random number generator, one at a time | a sample made by taking the first k individuals on a list and then stopping
convenience sample :: a sample made up of individuals chosen by a random process | a sample made up of every member of the population
voluntary response sample :: a sample of people chosen at random who then agree to take part | a sample of people who are required by law to respond
undercoverage :: a flaw in which the sample is too small to give a precise estimate | a flaw in which some individuals are counted more than once
nonresponse bias :: bias that arises when the same people are surveyed more than once | bias that arises when a sample is chosen from volunteers
response bias :: bias that arises when a random sample happens, by chance alone, to differ from the population it was drawn from | bias that arises when the researcher chooses a sample that is too small to represent every part of the population
census :: a study that collects data from a random sample of the population | a study that assigns treatments to every individual
observational study :: a study that surveys every member of a population | a study that records data only on volunteers
experiment :: a study in which the researcher records what individuals choose to do without interfering in any way | a study in which the researcher surveys a random sample of a population about its opinions or habits
confounding :: a situation in which a treatment has no effect on the response at all | a situation in which subjects know which treatment they received
placebo effect :: a response caused by the active ingredient in a treatment | a difference between groups that arises from chance alone
control group :: a group that receives the new treatment being tested so that its effect can be measured directly | a group of volunteers who choose not to take part and whose results are left out of the study
random assignment :: using chance to decide which members of a population are chosen for a study | letting experimental units choose which treatment to receive
blocking :: grouping units at random and then giving every unit in a group the same treatment | keeping subjects and evaluators unaware of which treatment each unit received
double-blind experiment :: an experiment in which the subjects do not know which treatment they received but the people measuring the response do | an experiment in which each subject receives both treatments in a random order and serves as his or her own comparison
matched pairs design :: a design that assigns every unit to one of two treatments completely at random | a design that divides units into several blocks and compares many treatments within each
replication :: repeating the measurement on a single experimental unit many times to reduce errors in measurement | using chance to decide which treatment each unit receives so that groups are alike at the start
""")

WRONG["lang"] = concepts("""
exigence :: the limit on time or length under which a writer has to work | the difficulty that an audience has in following a text on an unfamiliar subject
audience :: the people whom a text is about | the people who agreed with the writer before they had read a word
purpose :: the subject that a text discusses | the good that a text turned out to do, whatever its writer had in mind when it was written
context :: the subject of a text and the opinion that its writer holds of it | the books and other sources that a writer has consulted before beginning to write
ethos :: an appeal to the customs of a place | an appeal to what has always been thought right or done in the past
pathos :: an appeal to custom | an appeal that asks the audience to remember what has been said earlier in the speech
logos :: an appeal made through a memorable phrase or slogan | an appeal to a sign or symbol that the audience will know at once
concession :: a statement that the writer's whole argument was wrong | a promise to come back to an opposing point later in the essay
refutation :: a refusal to discuss any opposing point | a restatement of the writer's own claim in stronger and plainer terms
counterargument :: a mistake in reasoning that weakens the writer's own case | a second claim by the writer that goes further than the first one did
qualifier :: a word that makes a claim sound more certain | a fact about writers that shows they are fit to speak on their subject
thesis :: a question that an essay raises and leaves for its readers to answer | the opening sentence of an essay, whatever that sentence happens to say
inductive reasoning :: reasoning that rules out every explanation except one | reasoning backward from a result to the single thing that must have caused it
deductive reasoning :: reasoning that removes the weak points of an argument until only the strong ones are left | reasoning that offers the most likely explanation of a surprising fact
analogy :: a brief and amusing story told before an argument begins | a contrast showing that two things which seem alike are in fact different
hasty generalization :: a general statement that is true but is offered without support | a judgment announced before the other side has been allowed to speak
ad hominem :: an argument addressed to one listener instead of to the whole audience | an appeal to the authority of a well-known person in place of evidence
straw man :: an imaginary person whose story is told in support of a claim | an argument that a speaker makes and then withdraws because it is weak
false dilemma :: a choice between two identical options | a decision that is made to look harder than it really is for the people who must make it
slippery slope :: a gradual change in the meaning of a word during an argument | an argument that moves so fast that some of its steps are left out
circular reasoning :: an argument that returns at its end to an image used at its beginning | an argument whose conclusion contradicts one of its own premises
false cause :: a claim that two events are unrelated because they happened at different times | a claim that nobody can know why something happened
bandwagon appeal :: an argument that something is true because an expert has said so | an argument that something is good because it is new and untried
red herring :: a false statement that is repeated until people come to believe it | an early hint of a conclusion that will be stated only at the end
anaphora :: the repetition of a word or phrase at the end of successive clauses or sentences | the repetition of the same consonant sound at the start of nearby words
parallelism :: the use of sentences of about the same length throughout a paragraph | the telling of two stories in turn so that each throws light on the other
antithesis :: similar ideas set in a balanced structure | a statement that seems to contradict itself but proves to be true
juxtaposition :: the separation of two related ideas by a long interruption | the placement of similar things together so that they blur into one
rhetorical question :: a question that a writer raises and then answers at once | a question addressed to an opponent who is expected to reply
understatement :: a statement that leaves out its main point by mistake | a bare statement of the facts that offers no opinion about them
hyperbole :: a false statement that the audience is meant to believe | a comparison that is carried on through the whole of a passage
verbal irony :: a statement that means more to the audience than the speaker knows | an outcome that is the reverse of what the audience was led to expect
metaphor :: a comparison of two unlike things that uses the word "like" or "as" | the use of a word whose sound imitates the thing that it names
allusion :: a direct quotation with its source named | a false impression that a writer creates in order to mislead the audience
periodic sentence :: a sentence that states its main clause first | a sentence that breaks off before its thought has been completed
imagery :: language that names ideas and feelings without describing them | the photographs and drawings that are printed beside a text
""")

WRONG["env"] = concepts("""
predation :: an interaction in which one organism lives inside another and slowly weakens it | an interaction in which two species hunt the same prey
mutualism :: an interaction in which one species benefits and the other is harmed | an interaction between members of one species that share food
commensalism :: an interaction in which both species benefit about equally and neither can survive without the other | an interaction in which one species benefits and the other is slowly harmed
parasitism :: an interaction in which one organism kills another outright and then feeds on its body over several days | an interaction in which an organism lives on a host and both benefit
competition :: an interaction in which two species divide a resource so that neither is limited by it | an interaction in which one organism feeds on another
resource partitioning :: the exclusion of one species by another that uses a resource more efficiently | the sharing of one food supply among the members of a single species, which lowers the survival of each
tundra :: a cold biome of coniferous forest with long, snowy winters and short, mild summers | a dry, treeless biome with hot days and very little rainfall
taiga :: a cold, treeless biome with permafrost and a short growing season | a biome of coniferous forest on high tropical mountains, where it is cool but never freezes
tropical rainforest :: a warm, wet biome near the equator with deep, nutrient-rich soil and few species | a warm biome of grasses and scattered trees with a long dry season
savanna :: a warm grassland biome with no trees at all and no dry season in any year | a warm, wet forest biome with rain in every month of the year
desert :: a biome that is hot in every month of the year, whatever its rainfall | a biome that receives 50 to 75 cm of precipitation a year, most of it as winter snow
estuary :: a body of fresh water that collects behind a dam on a river and floods the valley upstream of it | a shallow part of the ocean above the continental shelf
gross primary productivity :: the energy that producers have left for growth and reproduction after their own respiration | the total energy stored in the bodies of all the consumers in an ecosystem
net primary productivity :: the total energy that producers capture through photosynthesis | the energy that consumers lose as heat each time one organism feeds on another
trophic level :: the number of species that feed on a given organism | the amount of energy that is lost as heat each time one organism eats another
ten percent rule :: the approximate share of energy that is lost as heat at each feeding step | the share of the sunlight striking an ecosystem that its producers convert to chemical energy
food web :: a single line of feeding relationships from one producer to one top predator | a diagram of the energy stored at each feeding step
decomposer :: an organism, such as a plant or alga, that makes its own food from sunlight or chemicals and supports the consumers above it | an organism that hunts and feeds on living animals
carbon cycle :: the movement of an element from weathered rock through soil, water and living things and back to sediment, with no important gas phase | the passage of energy from the sun through producers to consumers
nitrogen fixation :: the conversion of nitrates in the soil back into nitrogen gas by bacteria that live without oxygen | the uptake of nitrates from the soil by plant roots
denitrification :: the conversion of nitrogen gas into forms that plants can use | the conversion of ammonia into nitrates by soil bacteria
phosphorus cycle :: the movement of an element between the atmosphere and living things, mainly as a gas | the movement of water among the oceans, the air and the land through evaporation, precipitation and runoff
transpiration :: the uptake of water from the soil by the roots of plants | the change of liquid water on the ground into vapor without passing through a plant
infiltration :: the flow of water over the land surface into streams | the rise of groundwater toward the surface through plant roots
species richness :: the number of individuals of each species in an area | the variety of genes within one population
genetic diversity :: the number of different species living in an area | the variety of habitats found within a region
keystone species :: the species with the largest population in its community, which therefore uses most of its resources | a species whose members are the largest animals in their community
island biogeography :: the theory that species on islands evolve faster than species on continents | the theory that the number of species in an isolated habitat depends only on its climate and on the length of time it has existed
ecosystem services :: the work that people do to restore damaged natural systems | the products that people manufacture from natural resources
provisioning service :: a benefit from nature's control of floods, climate or disease | a benefit from nature that people can enjoy only by leaving it completely untouched
regulating service :: a benefit from nature in the form of a product such as food, fiber, fuel or fresh water | a benefit from the laws that protect natural areas
habitat fragmentation :: the complete conversion of a habitat to farmland or housing | the gradual replacement of one community by another over time
ecological tolerance :: the largest population of a species that an area's food, water and shelter can support over time | the ability of a community to return to its original state after a disturbance
primary succession :: the regrowth of a community after a fire or storm that leaves the soil | the final, stable community that develops in an area
secondary succession :: the development of a community on bare rock or sand that has never had any soil | the loss of species from a community after a disturbance
pioneer species :: the organisms that dominate a mature, stable community at the end of succession | the last organisms to arrive as a community develops
generalist species :: a species that needs a narrow range of food and habitat | a species that produces many offspring and gives each of them very little care
specialist species :: a species that can use many kinds of food and habitat | a species whose population stays near what its habitat can support
K-selected species :: a species with many small offspring that receive no parental care and a population that rises and crashes with conditions | a species that can live in many habitats and eat many foods
r-selected species :: a species with few offspring, each given long care, and a population that changes little from year to year | a species that needs one narrow kind of habitat
survivorship curve :: a graph of the size of a population over time | a graph of the average number of offspring that females of a population have at each age
carrying capacity :: the size at which a population is growing at its fastest rate | the number of individuals of a species living in a given area at one moment
overshoot :: the leveling off of a population's growth as it approaches the largest size its environment can support | the rapid growth of a small population with plentiful resources
density-independent factor :: a limit on population that acts only when the population is at its most crowded |a resource whose shortage limits the growth of a population
total fertility rate :: the number of births per 1,000 people in a year | the number of children needed to keep a population the same size
replacement-level fertility :: the average number of children that a woman in a given country actually has in her lifetime | the birth rate at which a population doubles in one generation
demographic transition :: the movement of people from rural areas to cities as a country industrializes and develops | the shift of a country from low birth and death rates to high ones
age structure diagram :: a graph of a country's birth rate and death rate over the course of its development | a map showing where a country's people live
convergent boundary :: a place where two plates pull away from each other and new crust forms | a place where a plate moves over a stationary hot spot
divergent boundary :: a place where two tectonic plates collide | a place where one plate slides sideways past another
transform boundary :: a place where one plate sinks beneath another | a place where new crust forms as plates separate
watershed :: an underground layer of rock that holds water | the level below which the ground is completely saturated with water
soil horizon :: the share of sand, silt and clay particles in a sample of soil | the depth to which plant roots reach
soil texture :: the amount of organic matter in a soil | the arrangement of a soil into distinct layers
porosity :: the ease with which water moves through soil or rock | the share of a soil's weight that is clay
permeability :: the fraction of a soil or rock that is made up of empty pores | the ability of a soil to hold nutrients on its particles
troposphere :: the layer of the atmosphere that holds the ozone layer | the outermost layer of the atmosphere, which fades into space
stratosphere :: the layer of the atmosphere nearest the ground, where clouds and storms form | the layer of the atmosphere where most water vapor is found
Coriolis effect :: the rising of warm air at the equator and its sinking at about 30° latitude | the pull of the moon and sun on the oceans
El Niño :: a periodic warming of the western tropical Pacific that brings drought to Peru | a seasonal reversal of winds that brings heavy rain to South Asia
Green Revolution :: the late-twentieth-century shift away from synthetic chemicals toward organic farming, crop rotation and local markets | the first domestication of plants and animals about ten thousand years ago
monoculture :: the planting of several crops together in one field | the planting of one small plot with many varieties of the same crop
tilling :: the planting of seeds in undisturbed soil through the last crop's residue | the planting of a cover crop to protect soil between harvests
slash-and-burn agriculture :: the planting of crops in level strips along the contours of a slope so that rain soaks in and soil stays in place | the growing of crops among trees that are left standing
drip irrigation :: the flooding of a whole field with water from a canal | the spraying of water over a whole field from a long rotating arm
salinization :: the loss of topsoil to wind and water | the saturation of soil with water as the water table rises
waterlogging :: the crusting of soil with salt left behind when irrigation water evaporates | the lowering of the water table by heavy pumping
integrated pest management :: the control of pests by spraying one broad-spectrum chemical on a fixed schedule, whether or not pests are present | the control of pests without any use of chemicals
pesticide resistance :: the buildup of a pesticide in the tissues of animals that feed on sprayed crops | the killing of helpful insects along with the pests
concentrated animal feeding operation :: a ranch on which livestock graze freely over open land and are moved from pasture to pasture | a fenced pond in which fish are raised
overgrazing :: the raising of large numbers of animals in crowded pens | the moving of livestock from pasture to pasture often enough that the plants in each can recover
aquaculture :: the catching of wild fish with large nets | the growing of crops in water without soil
tragedy of the commons :: the overuse of privately owned land by its owner for short-term profit | the passing of a cost, such as pollution, to people who took no part in the sale or purchase that produced it
maximum sustainable yield :: the largest harvest that can be taken from a population in a single year before it is wiped out | the largest population that an environment can support
bycatch :: the catching of more fish than a population can replace | the fish that a boat is licensed to catch
ecological footprint :: the total mass of carbon dioxide and other greenhouse gases that a person's activities release in a year | the area of land that a person owns or occupies
clearcutting :: the removal of only the oldest trees from a forest | the planting of trees on land that has been logged
selective cutting :: the harvest of every tree on a tract in a single operation | the replanting of a logged area with seedlings of a single fast-growing species of tree
prescribed burn :: a wildfire that is allowed to burn without any control | a strip of cleared land made to stop a fire from spreading
surface mining :: the extraction of minerals through shafts and tunnels | the dissolving of minerals underground with chemicals and the pumping of the solution to the surface
overburden :: the waste left after ore has been crushed and processed | the rock that contains enough of a mineral to be worth mining
tailings :: the soil and rock that must be removed to reach an ore deposit | the metal that remains after ore is smelted
urban sprawl :: the movement of people from the countryside into dense city centers | the building of dense housing close to public transit
impervious surface :: a layer of rock or clay that holds groundwater | a surface of gravel or porous pavers that lets rain soak into the ground
nonrenewable resource :: a resource that is replaced as fast as it is used | a resource that cannot be used up however fast it is consumed, such as sunlight or wind
cogeneration :: the burning of two fuels together in one power plant | the storage of electricity for use at times of peak demand
coal :: a solid fossil fuel formed from ancient plant matter, which burns with almost no ash, soot or sulfur dioxide |a solid fuel that releases the least carbon dioxide per unit of energy
natural gas :: a fossil fuel made mostly of carbon that is mined as a solid and burned mainly for electricity | a fuel made by fermenting crops such as corn
hydraulic fracturing :: the removal of the rock and soil above a deposit in order to reach coal or oil sands that lie near the surface | the pumping of steam into old wells to thin heavy oil
nuclear fission :: the joining of light atomic nuclei to release energy | the natural decay of an unstable nucleus over time
radioactive half-life :: the time needed for all of a radioactive sample to decay | half the time needed for a radioactive sample to become safe
photovoltaic cell :: a device that uses sunlight to heat water for a building | a device that stores electricity made by wind turbines
passive solar design :: the use of pumps, fans and rooftop collectors to gather the sun's heat and move it through a building's rooms | the use of panels to convert sunlight into electricity
hydroelectric power :: electricity generated by passing a current through water to split it into two gases | electricity generated from steam heated by burning fuel
geothermal energy :: energy from the sun stored in the upper layer of the ocean | energy released by burning gases from landfills
biomass :: the total energy stored in fossil fuels | fuel made from the remains of ancient plants
primary pollutant :: a harmful substance that forms in the air from other emissions | the most abundant harmful substance in a sample of air
secondary pollutant :: a harmful substance released directly into the air from a tailpipe or smokestack | a harmful substance present in the air in small amounts
particulate matter :: gases that react in sunlight to form ozone | gases too heavy to rise, which collect near the ground
acid deposition :: rain made acidic by the carbon monoxide that vehicles and furnaces release | the settling of soot and dust on buildings
photochemical smog :: a gray haze of smoke and sulfur dioxide that forms over cities burning large amounts of coal in cold weather | a haze of water droplets that forms on cold mornings
thermal inversion :: a layer of cold air above warmer air near the ground, which disperses pollutants | the warming of a city compared with the countryside around it
catalytic converter :: a device that removes soot particles from a smokestack's exhaust by giving them an electric charge | a device that recovers gasoline vapor at a filling station
scrubber :: a device that uses charged plates to remove ash from exhaust | a device in a car's exhaust system that converts carbon monoxide and nitrogen oxides to less harmful gases
electrostatic precipitator :: a device that sprays exhaust gases with a limestone slurry to remove sulfur dioxide | a device that filters exhaust through fabric bags
radon :: a gas given off by new carpet, paint and furniture that irritates the eyes and throat | a radioactive metal that is mined as fuel for nuclear reactors
volatile organic compound :: a metal that is released as a vapor when coal is burned | a carbon-based chemical that does not evaporate or break down
noise pollution :: excess artificial light that disrupts wildlife at night | the crowding of radio channels by too many transmitters
point source :: pollution that comes from many scattered places | the place where a river begins
nonpoint source :: a single pipe, ditch or smokestack from which pollution is discharged into the environment | a source of pollution that lies outside a watershed
eutrophication :: the clouding of water by soil washed from farms and building sites | the buildup of a toxin in the tissues of fish
hypoxia :: a condition of very high nutrient levels in water | a condition of low pH in water
biochemical oxygen demand :: the amount of oxygen dissolved in a sample of water | the least amount of dissolved oxygen that fish and other animals need in order to survive in water
bioaccumulation :: the rise in a substance's concentration from each feeding level to the next one up | the breakdown of a substance by living things
biomagnification :: the buildup of a substance in the body of one organism over the course of its lifetime | the dilution of a substance as it moves up a food chain
LD50 :: the dose of a substance that kills all of a test population | the largest dose of a substance that has no effect on test animals
endocrine disruptor :: a chemical that damages the nervous system | a chemical that causes cancer
sanitary landfill :: an open pit where solid waste is dumped and left without any liner, compaction or cover | a plant where waste is burned to make electricity
leachate :: the methane and other gases given off by buried waste as it decays without oxygen | the soil used to cover buried waste each day
composting :: the burning of organic waste at high temperature to reduce its volume | the burial of organic waste in lined cells
stratospheric ozone depletion :: the buildup of a harmful gas near the ground on sunny days | the warming of the lower atmosphere by gases that trap heat leaving Earth's surface
chlorofluorocarbons :: gases from burning fossil fuels that react to form acid rain | natural gases, such as water vapor and carbon dioxide, that trap most of the heat leaving Earth's surface
greenhouse effect :: the warming of Earth's surface as the ozone layer thins and admits more ultraviolet light | the warming of cities by pavement and buildings
global warming potential :: a measure of how much of a gas a country releases each year | a measure of how long a gas remains in the atmosphere before it is broken down or absorbed by the ocean
carbon sequestration :: the release of stored carbon when forests are cleared | the trading of permits to emit carbon dioxide
albedo :: the share of incoming sunlight that a surface absorbs | the heat that a surface gives off at night
positive feedback loop :: a process in which a change causes effects that reduce the original change | a process that benefits an ecosystem
thermal expansion :: the rise in sea level caused by the melting of glaciers and ice sheets | the spread of warm surface water toward the poles
ocean acidification :: the rise in the pH of seawater as it warms | the pollution of seawater by acid rain
coral bleaching :: the breaking of reefs by storms and boat anchors | the dissolving of the limestone skeletons of reef-building animals as seawater becomes more acidic
invasive species :: a native species whose numbers have grown quickly after a predator was removed | a species that people have moved to a new area where it causes no harm
endangered species :: a species that no longer exists anywhere | a species found in only one place on Earth
temperate grassland :: a biome of grasses that is warm in every month and has two rainy seasons a year | a biome of grasses and reeds that grow in standing water for most of the year
temperate seasonal forest :: a biome of broadleaf trees that keep their leaves all year, with warm, wet weather in every month | a biome of low, tough-leaved shrubs with mild, wet winters and hot, dry summers
wetland :: a deep lake whose cold bottom water never mixes with the water at its surface | a stretch of fast, shallow water where a stream runs over rocks
indicator species :: a species that is the most abundant in its ecosystem and so is the easiest to count | a species that people have chosen as the symbol of a conservation campaign
cultural service :: a benefit from nature in the form of a crop or animal that people have domesticated | a benefit that people create by building parks, gardens and zoos in cities
supporting service :: a subsidy that a government pays to farmers who protect wildlife on their land | a benefit that people receive from nature only through recreation and tourism
density-dependent factor :: a limit on population that weakens as the population becomes more crowded | a change in the weather that kills a fixed share of a population, whatever its size
biotic potential :: the number of offspring that an average female actually raises to adulthood | the total mass of living tissue that a population adds in one year
infant mortality rate :: the number of deaths in a year for every 1,000 people in a population | the share of women who die of causes related to pregnancy or childbirth
rain shadow :: a wet region on the side of a mountain range that faces the wind | a dry belt near 30° latitude where air that rose at the equator sinks
La Niña :: a cold current that flows north along the coast of South America in every year | a yearly shift of the winds that brings a dry season to South Asia
desertification :: the natural shift of a desert's sand dunes with the prevailing wind | the planting of drought-resistant crops on land too dry for ordinary ones
crop rotation :: the growing of two crops in alternating strips across the same field in one season | the plowing of a harvested crop's stalks back into the soil
genetically engineered crop :: a crop bred over many generations by saving seed from the best plants | a crop grown without synthetic fertilizers or pesticides
saltwater intrusion :: the flooding of coastal streets by seawater during the highest tides | the washing of road salt into streams and lakes with melting snow
wind energy :: the use of moving air to cool a building without fans or air conditioners | electricity generated by burning gas in a turbine like a jet engine
hydrogen fuel cell :: a device that burns hydrogen in an engine to turn a generator | a device that stores electricity in chemicals and must be recharged from the grid
crude oil :: a liquid fuel pressed from the seeds of crops such as soybeans and canola | a liquid fossil fuel that is burned just as it comes from the ground, with no refining
carbon monoxide :: a colorless, odorless gas that animals breathe out and plants take in | a brown gas from engines that reacts in sunlight to form smog
asbestos :: a metal once added to paint and gasoline, which can damage a child's developing brain | a gas given off by the glues in pressed-wood furniture and paneling
thermal pollution :: the warming of the whole atmosphere by gases that trap heat | the smoke and heat given off by wildfires and burning fields
persistent organic pollutant :: a natural carbon-based chemical that bacteria break down within a few days | a metal, such as lead or mercury, that stays toxic however long it lies in soil
secondary treatment :: the stage of sewage treatment in which screens and settling tanks remove large objects and solids | the stage of sewage treatment in which chlorine, ozone or ultraviolet light kills the remaining microbes
hydrofluorocarbons :: synthetic compounds that destroy ozone faster than the refrigerants they replaced | natural gases released by the oceans that help to rebuild the ozone layer
""")

WRONG["mac"] = concepts("""
scarcity :: the condition in which a good's price is too high for most buyers to afford | a temporary situation in which sellers run out of a product at the current price
opportunity cost :: the total amount of money spent in order to obtain a good or service | the value of all the alternatives given up when a choice is made, added together
marginal analysis :: the comparison of the total benefit of an activity with its total cost over its whole life | the study of how an entire economy grows and changes over time
production possibilities curve :: a graph of the quantities of one good that buyers are willing to purchase and sellers are willing to offer at each price | a graph of the output a firm can produce as it hires additional workers
absolute advantage :: the ability to produce a good using resources that no other producer has any access to | the ability to sell a good at a lower price than any competitor
comparative advantage :: the ability to produce more of a good than another producer with the same resources | the ability to produce every good more cheaply than a trading partner can
specialization :: the production by one person or country of everything it consumes | the division of a market among a few large producers
terms of trade :: the taxes and limits that a government places on imported goods | the difference between the value of a country's exports and its imports
law of demand :: the principle that a higher price increases the quantity buyers want | the principle that, other things equal, buyers want more of a good when their incomes rise
law of supply :: the principle that a higher price reduces the quantity sellers offer | the principle that, other things equal, sellers offer more of a good when their costs of production rise
shortage :: a situation in which a good's price has risen so high that most buyers can no longer afford it | a situation in which a resource is limited relative to people's wants
surplus :: a situation in which sellers have sold every unit they brought to market at the current price | the amount by which a firm's revenue exceeds its total costs
gross domestic product :: the market value of all goods and services produced by a country's citizens, wherever they live | the total income that a country's households have left after paying taxes
nominal GDP :: the value of a country's final output after subtracting the value of the capital worn out in producing it | the value of a country's output per person in a given year
real GDP :: the value of a country's final output measured in the prices of the current year | the value of a country's output after subtracting worn-out capital
business cycle :: the steady long-run rise in an economy's capacity to produce | the seasonal rise and fall of sales in industries such as retailing and farming
GDP deflator :: a price index for a fixed basket of goods and services bought by a typical urban household, found by dividing its current cost by its base-year cost | the amount by which output at current prices exceeds output at base-year prices
consumer price index :: a measure of the prices of all final goods and services produced in an economy | a measure of the average income of a typical household after it has been adjusted for changes in the cost of living
inflation :: a rise in the price of one good relative to the prices of other goods | a sustained rise in the quantity of goods and services an economy produces
labor force :: all people aged 16 and over, whether or not they are working or looking for work | all people who currently hold a full-time or part-time job
unemployment rate :: the percentage of the adult population that does not have a job | the percentage of the labor force that has been out of work for more than six months
frictional unemployment :: joblessness caused by a recession that reduces spending throughout the economy | joblessness of workers whose skills are no longer wanted by any employer
structural unemployment :: joblessness of workers who are briefly between jobs while they search for a position that suits them | joblessness that rises and falls with the seasons of the year
cyclical unemployment :: joblessness that remains even when the economy is producing at its full potential | joblessness caused by new technology that makes certain skills obsolete
aggregate demand :: the quantity of a single good that buyers want at each price | the total quantity of output that firms are willing to produce and sell at each price level
short-run aggregate supply :: the total quantity of goods and services that buyers want at each price level | the level of output an economy produces once every wage and price has fully adjusted to a change in total spending
long-run aggregate supply :: the total output firms produce at each price level while wages are fixed by contract, shown as an upward-sloping curve | the largest output an economy has ever produced
full-employment output :: the level of real GDP at which every adult in the country has a job | the largest output an economy can produce for a short time by overworking its resources
recessionary gap :: the amount by which an economy's output this year is below what it produced in the year before | the amount by which government spending exceeds tax revenue in a downturn
inflationary gap :: the amount by which this year's rate of inflation is above the rate the central bank aims for | the difference between the nominal and the real rate of interest
demand-pull inflation :: a rise in the price level caused by higher costs of production | a fall in the price level caused by a sharp drop in total spending across the economy
cost-push inflation :: a rise in the price level that people expect and build into their wage contracts | a rise in the price level caused by a larger money supply
stagflation :: a combination of falling prices and falling output | a combination of rising prices and rapidly rising output
sticky wages :: pay that rises automatically each year with the cost of living | pay that is set by the government and cannot fall below a legal minimum
wealth effect :: the change in exports that results when a change in the price level alters the prices foreigners pay | the rise in total income that follows an initial increase in spending as each dollar is spent again and again by others
long-run self-adjustment :: the return of an economy to full employment as the government changes its taxes and spending | the tendency of prices to stay fixed when demand changes
fiscal policy :: the use of the money supply and interest rates to influence the economy | the rules that govern how much banks may lend
expansionary fiscal policy :: a purchase of government bonds by the central bank meant to lower interest rates and raise spending | a law requiring the government to spend no more than it collects in taxes each year
contractionary fiscal policy :: a sale of government bonds by the central bank meant to raise interest rates and slow spending | a limit set by law on the total amount that the government is allowed to borrow
automatic stabilizers :: spending increases and tax cuts that Congress debates and passes after a recession has begun | limits on the size of the deficit that a government may run
policy lag :: the time it takes an economy to return to full employment by itself when no policy is used | the period for which a tax cut or spending program remains in effect
marginal propensity to consume :: the fraction of total income that households spend | the fraction of an additional dollar of income that is saved
marginal propensity to save :: the fraction of total income that households save | the fraction of an additional dollar of income that is spent on imports
spending multiplier :: the ratio of the change in tax revenue to the change in real GDP that caused it | the fraction of each additional dollar of income that households choose to spend instead of saving it
tax multiplier :: the ratio of the total change in real GDP to the change in government purchases that caused it | the share of an additional dollar of income that is paid in taxes
budget deficit :: the amount by which a country's spending on imports exceeds its earnings from exports in one year | the interest that a government must pay each year on what it has borrowed
national debt :: the total amount that a country's residents owe to lenders in other countries | the total amount that a country's households and firms owe to banks
crowding out :: the reduction in household consumption caused by an increase in income taxes that lowers take-home pay | the fall in exports caused by government limits on trade
medium of exchange :: the function of money as a reserve that banks must hold against their customers' deposits | the function of money as a common measure for stating prices
store of value :: the function of money as something accepted in payment for goods | the function of money as a standard for stating prices and recording debts
unit of account :: the function of money as a record of how much each customer has deposited in a bank | the function of money as a way to save purchasing power
M1 :: a measure of the money supply made up of savings accounts, certificates of deposit and money market funds | a measure of the reserves that banks hold at the central bank
demand deposit :: a bank account from which funds can be withdrawn only after a fixed term | the amount of money that the public wants to hold at each interest rate
fractional reserve banking :: a system in which banks must keep every dollar of their deposits on hand | a system in which only the central bank is allowed to accept deposits and make loans to firms
required reserves :: the funds a bank holds above the legal minimum and is therefore free to lend out | the total deposits that customers have placed in a bank
excess reserves :: the deposits that a bank has accepted beyond the amount for which it is insured | the loans that a bank has made beyond what regulators allow
money multiplier :: the total change in real GDP that results from each dollar of new government spending, equal to one divided by the marginal propensity to save | the number of times a dollar is spent in a year
bond :: a share of ownership in a corporation that entitles its holder to a part of the firm's profits | a deposit in a bank that can be withdrawn at any time
nominal interest rate :: the rate of interest after the rate of inflation has been subtracted | the rate that banks charge one another for overnight loans
real interest rate :: the stated rate of interest on a loan, before any adjustment | the rate of interest that the central bank charges on its loans to banks
central bank :: the largest commercial bank in a country, which holds most of its deposits | the government department that collects taxes and pays the government's bills
open market operations :: the lending of reserves by the central bank directly to commercial banks that are short of funds | the buying and selling of foreign currencies by the Treasury
discount rate :: the interest rate that banks charge their most creditworthy business borrowers for short-term loans | the amount by which a bond's price is below its face value
reserve requirement :: the fraction of deposits that banks choose to hold beyond the legal minimum | the interest rate that the central bank pays on balances banks keep with it
federal funds rate :: the interest rate the central bank charges on loans it makes to banks | the interest rate that the Treasury pays on the bonds it sells to the public
interest on reserves :: the rate banks pay the central bank when they borrow from it | the rate banks pay depositors on their savings accounts
expansionary monetary policy :: action by the central bank that shrinks the supply of money in order to push interest rates up and slow spending | a tax cut or spending increase meant to raise total spending
contractionary monetary policy :: action by the central bank that adds to the supply of money in order to bring interest rates down and lift spending | a tax increase or spending cut meant to reduce total spending
money demand :: the amount of new loans that households and firms want to take out from banks at each interest rate | the amount of money that the central bank chooses to supply
loanable funds market :: the market in which the central bank buys and sells government bonds, setting the nominal interest rate | the market in which currencies are exchanged
quantity theory of money :: the theory that a change in the money supply permanently changes real output and leaves the price level unchanged | the theory that money has no effect on prices
velocity of money :: the rate at which a country's supply of currency and deposits grows from one year to the next | the number of times banks can lend each dollar of reserves
short-run Phillips curve :: a curve showing that inflation and unemployment rise and fall together | a curve showing the output firms supply at each price level
long-run Phillips curve :: a downward-sloping line showing that lower unemployment can be bought permanently with higher inflation | a vertical line at the level of full-employment output
natural rate of unemployment :: the share of the labor force that is without work at the bottom of a typical recession | the lowest rate of joblessness that an economy has ever reached
expected inflation :: the rate at which prices actually rose over the past year | the rate of price increase that the central bank has set as its target
supply shock :: a sudden change in consumer or government spending | a gradual increase in the stock of capital and the skills of workers
deflation :: a fall in the rate at which the general level of prices is rising | a sustained fall in the quantity of goods and services produced
economic growth :: a rise in an economy's nominal output caused by higher prices | a recovery of output to its earlier level after a recession ends
productivity :: the total amount of output that an economy produces in a year | the number of hours that an average employee works in a typical week of the year
human capital :: the money that workers have saved and invested for retirement | the total number of people who are working or looking for work
physical capital :: the stocks, bonds and bank deposits that households and firms own | the land and natural resources used in producing goods
technological progress :: an increase in the number of machines available to each worker | an increase in the share of the population that has a job
supply-side policy :: government action meant to increase total spending by raising its own purchases or cutting taxes during a recession | central bank action that lowers interest rates
balance of payments :: the difference between what a government spends and what it collects in taxes in a single year | the record of a country's exports and imports of goods only
current account :: the part of a country's international accounts that records purchases and sales of stocks, bonds and real estate | the checking accounts held in a country's banks
capital and financial account :: the part of a country's international accounts that records trade in goods and services | the record of a government's spending on roads and buildings
trade deficit :: the amount by which a government's spending exceeds its tax revenue | the amount by which a country's exports exceed its imports
net exports :: the total value of the goods and services a country sells abroad | the value of a country's imports minus the value of its exports
capital inflow :: the movement of a country's savings abroad to buy foreign assets | the payment that a country receives for the goods it exports
exchange rate :: the interest rate that banks in one country charge banks in another | the ratio of one country's price level to another country's
foreign exchange market :: the market in which countries trade goods and services | the market in which savers lend to borrowers in other countries
appreciation :: a rise in the prices of goods and services within a country over a year | an increase in the quantity of a currency that a central bank issues
depreciation :: a fall in the prices of goods and services within a country over a year | a decrease in the quantity of a currency that a central bank issues
tariff :: a payment from the government to domestic producers for each unit they sell abroad | a rule that imported goods must meet the same safety standards as domestic ones
quota :: a tax that is collected on each unit of a good that is imported | a complete ban on trade with another country
final good :: a good that has been fully paid for by the buyer | a good used up by a firm in producing something else
intermediate good :: a good of medium quality and price | a good that is bought by a household for its own use
value added :: the total amount for which a firm sells its output | the tax collected on a good at each stage of production
underground economy :: the extraction of minerals, oil and gas from below the surface of the land | goods made in a country by foreign firms
expenditure approach :: the calculation of GDP by adding the incomes that households earn from wages, rent, interest and profit | the totaling of government spending
income approach :: the calculation of GDP by adding what households, firms, government and foreigners spend on final output | the totaling of tax revenue
circular flow :: the regular rise and fall of output over the course of the business cycle | the movement of goods between countries that trade with each other
GDP per capita :: a country's total output divided by the number of people who hold jobs | a country's total output in its capital city
consumption :: spending by firms on machinery, buildings and additions to their inventories | the using up of capital goods over time
investment spending :: the purchase of stocks and bonds by households that are saving for the future | household spending on durable goods such as cars
government purchases :: all payments by government, including benefits for which nothing is received in return | spending by government on imports only
transfer payment :: a payment from a household to a firm in exchange for a good or service | a payment that moves money between two banks
liquidity :: the rate of return that an asset pays its holder each year | the total value of the assets that a person or firm owns
stock :: a certificate of debt that pays its holder a fixed rate of interest | the goods that a firm holds in its warehouse
rate of return :: the price at which an asset can be sold today | the interest rate that the central bank charges
opportunity cost of holding money :: the loss in what a dollar can buy when the price level rises | the fee that a bank charges each month to keep a checking account open
financial intermediary :: a government agency that insures deposits against the failure of a bank | a firm that sells goods on credit
bank assets :: the things a bank owes to others, chiefly the deposits of its customers | the profits a bank pays to its owners
bank liabilities :: the things a bank owns or is owed, such as reserves and loans | the fines a bank pays to regulators
monetary base :: the total of checkable deposits and savings deposits held at commercial banks | the lowest interest rate that banks charge
M2 :: a measure of the money supply that counts only the currency held by the public and the reserves that banks keep on deposit at the central bank | total bank lending
private saving :: the amount by which a government's tax revenue exceeds its spending | the profits that firms pay out to their owners
public saving :: the income that households have left after paying taxes and buying goods | the money that citizens deposit in government-owned banks
national saving :: the total amount that a country's residents have deposited in its banks | the gold and foreign currency held by a central bank
labor force participation rate :: the percentage of the labor force that currently holds a job | the percentage of the adult population that has a full-time job
discouraged worker :: a person who has a part-time job but wants to work full time | a person who is out of work and has applied for jobs within the past four weeks
disinflation :: a drop in average prices from one year to the next | a fall in the price of one good relative to the prices of other goods
interest rate effect :: the change in total spending that results when the central bank moves its target for overnight loans | the extra interest that lenders charge to make up for the inflation they expect
exchange rate effect :: the change in the price level that results when a currency loses value against others | the change in investment that results when a central bank moves its target for interest rates
policy rate :: the interest rate that commercial banks charge their most reliable business borrowers | the interest rate that the Treasury pays on newly issued ten-year bonds
ample reserves :: a banking system in which banks must hold every dollar of their deposits and may lend none of it | a banking system in which reserves are so scarce that small changes in their quantity move interest rates
limited reserves :: a banking system in which banks are allowed to hold no reserves at all | a banking system in which reserves are so plentiful that overnight rates simply follow the interest paid on them
""")

WRONG["mic"] = concepts("""
normal good :: a good for which demand rises when its own price falls | a good that most households buy in about the same amount whatever their incomes
inferior good :: a good of lower quality than others sold in the same market | a good for which demand falls when its own price rises, other things equal
substitute goods :: two goods that are usually bought and used together | two goods whose prices tend to rise and fall together because they share inputs
complementary goods :: two goods that satisfy the same want, so that buyers choose one or the other | two goods that are produced together from the same raw material
change in quantity demanded :: a shift of the whole demand curve when buyers' incomes or tastes change | a change in the amount of a good that sellers bring to market
change in demand :: a movement from one point to another along a demand curve when the price of the good itself changes | a change in the price buyers must pay after a tax is imposed
consumer surplus :: the amount by which the quantity buyers want exceeds the quantity sellers offer at the current price | the total amount of money that buyers spend on a good in a market
producer surplus :: the amount by which the quantity sellers offer exceeds the quantity buyers want at the current price | the profit that remains after a firm pays all of its costs
deadweight loss :: the revenue that a government collects from a tax on a good | the money that sellers lose when a price ceiling forces them to accept less than the market price for their goods
price ceiling :: a legal minimum price, set above the market price | a tax that rises as the price of a good rises
price floor :: a legal maximum price, set below the market price | the lowest price at which a firm can cover its costs
tax incidence :: the total revenue that a government collects from a tax | the fall in the quantity sold that a tax causes
price elasticity of demand :: a measure of how strongly the price of a good responds to a change in the quantity sold | the slope of the demand curve
elastic demand :: demand for which the quantity bought stays almost the same when the price of the good rises or falls sharply | demand that increases when consumers' incomes rise
inelastic demand :: demand for which the percentage change in quantity is larger than the percentage change in income | demand that never changes over time
perfectly inelastic demand :: demand for which any rise in price, however small, reduces the quantity demanded to zero | demand for a good that has a great many close substitutes
total revenue test :: a method of finding a firm's profit by subtracting its total cost from its total revenue at each possible level of output | a comparison of this year's sales with last year's
income elasticity of demand :: a measure of how strongly consumers' incomes respond to a change in the prices that they must pay | the share of income spent on a good
cross-price elasticity of demand :: a measure of how strongly the quantity demanded of a good responds to a change in that good's own price over time | the ratio of two goods' prices
price elasticity of supply :: a measure of how strongly the quantity demanded responds to a change in the costs of production | the slope of the supply curve
utility :: the usefulness of a good as measured by the price buyers pay for it | the money a consumer has left after buying a good
marginal utility :: the total satisfaction from all the units of a good that a person consumes | the satisfaction from a good divided by its price
law of diminishing marginal utility :: the principle that a person's total satisfaction falls with each additional unit of a good that is consumed | the principle that people buy less of a good as its price rises
utility-maximizing rule :: the principle that a consumer does best by buying the good that gives the highest total satisfaction, whatever its price may be | the principle that all income should be spent
marginal product :: the total output of a firm divided by the number of workers it employs | the extra money a firm takes in when it sells one more unit of what it makes
law of diminishing marginal returns :: the principle that, with other inputs fixed, a firm's total output eventually falls to zero as it goes on hiring more and more workers | the principle that long-run average cost rises as a firm grows larger
fixed cost :: a cost that rises in step with the quantity of output produced | the total cost of production divided by the number of units made
variable cost :: a cost that stays the same whatever quantity of output is produced | a cost that the firm has already paid and cannot get back
marginal cost :: the total cost of production divided by the quantity of output | the cost of the inputs that do not change with output
average total cost :: the cost of the most expensive unit that the firm produces | the cost of labor and materials for a typical unit of output
explicit cost :: the value of the owner's own time and resources, for which no payment is made | a cost that cannot be recovered once it is paid
implicit cost :: a cost for which the firm writes a check to someone outside it, such as wages, rent or interest | a cost that is hidden from the firm's customers
accounting profit :: total revenue minus all opportunity costs, including those for which no money is paid | total revenue divided by total cost
economic profit :: total revenue minus only the costs that are paid in money | the profit a firm reports on its tax return
economies of scale :: the fall in average fixed cost in the short run as a firm spreads its overhead over more units | the savings from producing several different products together
diseconomies of scale :: the rise in marginal cost in the short run as more workers share a fixed amount of equipment | the fall in long-run average cost as a firm grows
perfect competition :: a market with many sellers of slightly different products | a market in which a few large firms compete fiercely with one another on price
price taker :: a firm that can set its own price because it has no close rivals in the market it serves | a firm that sells each unit to the highest bidder
short-run supply curve :: the portion of a competitive firm's average total cost curve that lies above marginal cost | the firm's demand curve
marginal revenue :: total revenue divided by the number of units sold | the additional profit from selling one more unit of output
profit-maximizing rule :: the principle that a firm should produce the quantity at which total revenue is as large as possible | the principle that price should equal average total cost
shutdown rule :: the principle that a firm should stop producing in the short run whenever price is below average total cost | the principle that a firm should leave an industry in the long run when it has losses
sunk cost :: a cost that changes with the quantity of output | the opportunity cost of resources that the firm owns
normal profit :: the profit that the average firm in an industry reports to its shareholders in a typical year of business | the largest profit a firm can earn
long-run equilibrium :: the state of a competitive market in which every firm earns the largest economic profit that it has ever made | the point at which a firm's revenue first covers its variable cost
free entry and exit :: the right of consumers to buy from any seller they choose | the ability of a firm to change its price without losing customers
allocative efficiency :: the production of each unit of output with the fewest possible workers | the equal division of goods among all consumers
productive efficiency :: the production of the mix of goods that consumers value most highly | the use of the newest technology available
monopoly :: a market with a single buyer of a product or resource | a market with a few large sellers who watch one another closely
barrier to entry :: a cost that a firm must pay in order to leave a market | a tax on goods brought in from another country
natural monopoly :: an industry in which one firm owns the entire supply of a natural resource, such as a mineral deposit or a spring | a monopoly created by a government license
price discrimination :: the practice of charging a price below cost for a time in order to drive rival firms out of the market altogether | the practice of charging more for higher quality
monopolistic competition :: a market with a few large sellers of identical products and high barriers | a market with one seller and many buyers
product differentiation :: the practice of charging different groups of customers different prices for a product that is identical | the production of several unrelated products by one firm
excess capacity :: the production of more output than consumers are willing to buy at the current price | the ownership of more factories than a firm's rivals have
oligopoly :: a market with many small sellers of differentiated products | a market with a single seller
cartel :: a single firm that controls the entire supply of a product | a group of buyers who agree to purchase from only one seller
game theory :: the study of how consumers divide their budgets among goods | the study of how firms choose the cheapest combination of labor and capital to produce a given output
dominant strategy :: the strategy chosen by the largest firm in a market, which its rivals then copy | a choice that is best only if the rival cooperates
Nash equilibrium :: an outcome in which the players together receive the highest total payoff that the game makes available to them | an outcome in which every player chooses the same strategy
derived demand :: the demand for a good that rises when the price of one of its substitutes goes up | the demand for a product that comes from advertising
marginal revenue product :: the additional output a firm gains by employing one more unit of an input | the total revenue a firm earns divided by the number of workers
marginal factor cost :: the total amount a firm spends on an input divided by the number of units it employs | the average wage a firm pays its workers
profit-maximizing hiring rule :: the principle that a firm should go on employing workers up to the point where the output added by the last one hired falls to zero | the principle that wages should equal average product
least-cost rule :: the principle that a firm should use only the input with the lowest price | the principle that a firm should hire each input until the marginal product of that input has fallen to zero
wage taker :: a firm that sets the rate of pay in its labor market because it is the only employer of that kind of worker there | a worker who accepts the first job offered
monopsony :: a market with a single seller of a product | a market in which a union represents all the workers
human capital :: the machines and buildings that workers use in production | the money a firm sets aside to pay its workers
compensating differential :: extra pay that rewards workers who have more education and training | the gap in pay between union and non-union workers
economic rent :: the price paid for the use of land or a building for a period of time | the return that just keeps a resource in its current use
labor union :: an association of employers that jointly sets wages for everyone working in an industry | a government agency that enforces workplace safety rules
minimum wage :: a legal ceiling on the hourly pay employers may offer | the lowest pay a worker is willing to accept for a job
negative externality :: a cost of an activity that is paid by the buyer through a higher price | a loss that a firm suffers when demand for its product falls and its revenue drops
positive externality :: a benefit of an activity that goes to the person who paid for it | a gain that a firm receives when the costs of its inputs fall and its profit rises
marginal social cost :: the cost that the production of one more unit imposes on bystanders alone | the total cost of producing a good
marginal social benefit :: the benefit that one more unit gives to the person who buys it | the total benefit of a good to all of society
Pigouvian tax :: a tax on income that takes a larger share from those who earn more | a payment to firms that reduce their pollution
subsidy :: a tax collected on each unit of a good that is sold | a legal limit on the quantity of a good that may be produced
public good :: a good that is provided by the government, whatever its characteristics | a good that is both rival and excludable
free rider :: a person who pays for a good but receives no benefit from it | a firm that enters a market without paying a license fee
nonrival :: describing a good for which there is only one producer | describing a good that people cannot be prevented from using, whether or not they have paid for it
nonexcludable :: describing a good that one person can use without leaving less for others | describing a good that everyone is required by law to buy
Lorenz curve :: a graph showing the trade-off between the rate of inflation and the rate of unemployment in an economy | a graph showing the tax revenue collected at each tax rate
Gini coefficient :: the share of a country's income received by the richest tenth of households | a number that measures the average income of a country
short run :: a period of less than one year | a period too brief for a firm to change the amount of labor or materials that it uses
long run :: a period of more than one year | a period in which the size of a firm's plant is fixed but its workforce can change
total product :: the additional output produced when one more worker is hired | the revenue a firm earns from all the goods it sells
average product :: the additional output from one more unit of an input | total output multiplied by the price
total revenue :: the amount that remains after a firm's costs are subtracted from its sales | the price of a good multiplied by the cost of making it
total cost :: the cost of the inputs whose quantity changes with output | the cost of producing one more unit
average fixed cost :: the rent, insurance and other overhead that a firm pays in a month | the fixed cost of producing one more unit of output
average variable cost :: the change in a firm's spending on inputs when output doubles | the change in variable cost from one more unit
break-even price :: the price equal to the minimum of average variable cost, below which a firm shuts down in the short run | the price at which revenue is greatest
returns to scale :: the change in output that results when one input is increased and the others are held fixed | the profit a firm earns as it grows larger
constant returns to scale :: the condition in which marginal cost stays the same as a firm hires more workers | the condition in which output does not change when inputs increase
minimum efficient scale :: the smallest output at which a firm can cover its variable cost | the lowest price at which a firm will produce
excise tax :: a tax on a person's total income from all sources | a tax on the value of land and buildings
progressive tax :: a tax that takes the same share of income at every level of income | a tax that rises each year with inflation
regressive tax :: a tax whose rate is cut each time the economy slows down | a tax that falls only on businesses, not on households
proportional tax :: a tax of the same dollar amount for every person, whatever his or her income | a tax in proportion to a household's size
marginal tax rate :: the share of a person's total income that is paid in taxes | the highest rate in the tax schedule
income redistribution :: the change in the prices of goods that follows a change in the incomes of the people who buy them | the taxing of all incomes at one rate
tariff :: a limit on the number of units of a good that may be imported | a payment to domestic firms for each unit they export
import quota :: a tax collected on each unit of a foreign good that enters a country | a ban on selling a good abroad
world price :: the price of a good inside a country that does not trade | the average of the prices charged in every country
antitrust law :: legislation that protects inventors from having their ideas copied | legislation that sets the lowest wage an employer may pay
socially optimal price :: a regulated price set at the level that gives the firm the largest profit | the price that an unregulated monopoly would choose
fair-return price :: a regulated price set equal to what the firm paid for its plant and equipment | the price at which a monopoly's profit is greatest
total surplus :: the amount by which the quantity supplied exceeds the quantity demanded at a price above equilibrium | the total revenue that sellers collect in a market
perfectly elastic demand :: demand for which buyers purchase the same quantity whatever the price | demand for which a price cut leaves total revenue exactly unchanged
unit elastic demand :: demand for which a one-dollar rise in price cuts the quantity sold by one unit | demand for which the quantity bought is the same at every price
perfect price discrimination :: the practice of charging every buyer the same price, equal to marginal cost | the practice of charging two groups of customers two different prices
socially optimal quantity :: the quantity at which the benefit of the last unit to its buyer equals its cost to its seller | the quantity at which a firm's profit is greatest
private good :: a good that is produced by a business, not by the government | a good that one person can use without leaving less for others
common resource :: a good that everyone can use at once without leaving less for anyone | a resource that is owned and managed by a single firm
lump-sum tax :: a tax collected on each unit of a good that a firm sells | a tax that takes the same percentage of every firm's revenue
""")
WRONG["mic"].update({term: WRONG["mac"][term] for term in (
    "scarcity", "opportunity cost", "marginal analysis", "production possibilities curve", "absolute advantage",
    "comparative advantage", "specialization", "terms of trade", "law of demand", "law of supply", "shortage", "surplus")})

WRONG["csp"] = concepts("""
program input :: data that a program sends to a screen, speaker or file | the instructions that make up a program's code
event :: a mistake that makes a program stop while it is running | a block of code that repeats a fixed number of times without any action from the user
user interface :: the part of a program that stores its data between runs | the written description of how a program was developed, who wrote it and what each part does
iterative development :: a process of writing an entire program once, from start to finish, and releasing it without changes | the repetition of a block of code
incremental development :: a process of writing every part of a program first and testing none of it until the whole is finished | the adding of 1 to a counter each time a loop runs
program documentation :: the instructions, written in a programming language, that the computer carries out when a program runs | a list of the errors found while testing a program
comment :: a message that a program displays on the screen to tell its user what to do next while it runs | a line of code that the computer runs before all the others
pair programming :: a practice in which two programs run at the same time on one computer and share its memory and files | the testing of a program by its users
syntax error :: a mistake that lets a program run from start to finish but makes it give the wrong output for some input | a mistake that appears only when a number is too large to store
logic error :: a mistake in spelling or punctuation that keeps a program from running at all | a mistake caused by a failure of the computer's hardware
run-time error :: a mistake that the programming language detects and reports before the program starts running | a mistake that makes a program run more slowly than expected
overflow error :: an error that occurs when a list is asked for an element beyond the last one it holds | an error caused by rounding a decimal number to fit the bits available
bit :: a group of four binary digits, enough to store one decimal digit | the smallest dot of color in a digital image, with a single value
byte :: a single binary digit, the unit in which all data is finally stored | a group of 1,000 binary digits
binary number :: a number written in base 10, using the digits 0 through 9 | a number that has exactly two digits
analog data :: data represented by separate values, such as the numbers in a list | data that has been compressed to save space
digital data :: data whose values change smoothly, with no steps between them | data that can be read only by a computer connected to the Internet
sampling :: the removal of detail from a file in order to make it smaller | the turning of stored numbers back into a smooth, continuous signal that a speaker or a screen can play
abstraction :: the addition of detail to a model so that it matches the real world as closely as possible | the conversion of a number from base 10 to base 2
roundoff error :: an error that occurs when a whole number is too large for the number of bits set aside to store it | a mistake made by a person typing in data
character encoding :: a scheme that scrambles text so that only the intended reader can understand it | a way of shrinking a text file by removing repeated letters
pixel :: the number of bits used to store each color in an image | the smallest unit of sound in a digital recording
lossless compression :: a reduction in file size that throws away detail people are unlikely to notice | the copying of a file without any change in its size
lossy compression :: a reduction in file size from which the original can be rebuilt exactly | the accidental loss of data when a file is sent over a network
information :: the raw facts and figures that are collected before anyone studies them | data that describes when and how other data was created
metadata :: the patterns and conclusions that people draw from data | a very large collection of data that is hard to process
data set :: a single value stored under a name in a program | a chart or graph that makes a pattern in a group of numbers easy to see
data cleaning :: the removal of every record that fails to support the conclusion that a researcher is hoping to reach from the data | the sorting of data
filtering :: the changing of every value in a table in the same way | the combining of two tables into one larger table
data transformation :: the choosing of only those records in a table that meet a stated condition | the display of values in a chart or map
visualization :: the storing of data in tables so that a computer can search it quickly | the collection of data from many volunteers
correlation :: a relationship in which a change in one variable is known to cause a change in another | a difference between two groups in a sample
data bias :: a random error that affects each measurement differently and averages out over many readings | the use of too little data
scalability :: the ability of a system to keep working correctly after some of its parts have failed or been removed | the number of users that a system has at one time
citizen science :: research that studies how people behave when they use computers | a science course offered free to the public online
crowdsourcing :: the practice of sending the same message or advertisement to a very large number of people at once | the storing of data on many computers
variable :: a value that is fixed when a program is written and cannot change while it runs | a procedure that returns a number
assignment statement :: an instruction that compares two values and gives true or false | an instruction that displays a value on the screen
initialization :: the changing of a stored value each time a loop repeats | the removal of a name and its value when a program ends
data abstraction :: the practice of storing every value in a program under its own separate name so that no detail of the data is hidden from view | the encryption of stored data
expression :: an instruction that displays a value on the screen for the user to read | a group of statements that run only when a condition is true
arithmetic operator :: a symbol that tests whether one value is larger than, smaller than or equal to another | a word that joins two conditions, such as AND or OR
modulus operator :: an operation that gives the whole-number result of a division and drops the remainder | an operation that rounds a number
order of operations :: the sequence in which the statements of a program are run | the rules that decide which of a program's procedures is called before the others
Boolean value :: a value that is either 0 or any positive whole number | a piece of text enclosed in quotation marks
string :: a single letter, digit or symbol | an ordered collection of numbers stored under one name
concatenation :: the removal of part of a piece of text | the comparison of two pieces of text to see whether they match
substring :: two pieces of text joined end to end | a piece of text written below the main line
sequencing :: the repetition of a block of code a fixed number of times, one pass after another | the choice of one block of code or another by a test
selection :: the execution of statements in the order in which they are written | the picking of the first item from a collection of values
iteration :: the use of a test to decide which part of a program runs | the running of statements one after another
hand tracing :: the automatic running of a program many times with random input to see whether it ever fails | a message a program prints when it fails
conditional statement :: a statement that runs a block of code a fixed number of times | a statement that stores a value under a name
nested conditional :: two IF statements written one after the other at the same level | an IF statement inside a loop
Boolean expression :: a piece of code that evaluates to a number | a piece of code that joins two pieces of text
relational operator :: a symbol that adds, subtracts, multiplies or divides two numbers | a word that reverses a condition
logical operator :: a symbol, such as < or ≥, that compares two numbers and reports whether the comparison holds | a symbol that gives the remainder of a division
counted loop :: a block that repeats until a test becomes true, however long that takes | a block that runs only once
condition-controlled loop :: a block that repeats a number of times fixed in advance, whatever happens | a block that repeats once for each value held in a list
infinite loop :: a block that repeats a very large but fixed number of times and then stops | a block that never runs at all
list :: a single value stored under a name | a named group of instructions that can be run when it is called
element :: the number that gives a value's position in an ordered collection | the name under which a collection is stored
index :: an individual value that is stored at some position in an ordered collection | the number of values that a collection holds
traversal :: the process of removing every value from an ordered collection | the sorting of a collection into order
append :: the adding of a value at the beginning of an ordered collection | the joining of two collections into one
insert :: the replacing of the value at a chosen position in an ordered collection with a new one, leaving the length unchanged | the swapping of two values in an ordered collection
procedure :: a single instruction that stores a value under a name | a value that a block of code hands back to the line that asked for it
parameter :: a value that the calling code supplies to a procedure at the moment the procedure is called | the result that a procedure sends back
argument :: a name in a procedure's definition that stands for a value to be supplied later | the value that a procedure hands back to the code that called it
return value :: a value passed into a procedure when it is called | the line of code to which a program goes back after a loop
procedural abstraction :: the rewriting of a procedure's instructions in full at every place in a program where they are needed | the removal of unused procedures
library :: a collection of data files, such as images and sounds, that a program reads while it runs | a document that explains how a program works
algorithm :: a programming language used to write instructions for a computer | a problem that no method can solve
simulation :: a program that controls a real machine directly | a test of a program with every input that a user could possibly give it
random number generator :: a procedure that returns the same value each time it is called | a procedure that sorts numbers into order
linear search :: a method that sorts a collection by repeatedly swapping neighboring items that are out of order | a method that looks only at the first and the last item of a collection
binary search :: a method that checks each item of a collection in order from the first to the last until the target turns up | a method that checks the first and last items of a collection, then the next two inward, and so on
efficiency :: a measure of how often a method gives the correct answer when it is tested | a measure of how many lines of code a program has
reasonable time :: a running time that doubles, or worse, each time one more item is added to the input | a running time of less than one second
unreasonable time :: a running time that grows in direct proportion to the size of the input | a running time of more than one minute
heuristic :: an approach that is guaranteed to find the best possible solution, however long the search takes | a proof that a problem cannot be solved
optimization problem :: a problem of rewriting a working program so that it uses less memory and time | a problem that no method can solve for every input
decision problem :: a problem of finding the best of many possible solutions | a problem for which every method runs too slowly
undecidable problem :: a problem that can be solved, but only by a method that takes far too long to be practical | a yes-or-no problem for which nobody has yet written a program
computer network :: a single computer with more than one processor | the collection of linked pages and files that web browsers request and display
packet :: the complete message that a sender wants to deliver, sent whole along a single fixed path | the path that data follows to its destination
routing :: the process of breaking a message into small pieces | the process of checking that data arrived without errors
protocol :: a device that passes data from one network to another | the unique number that identifies a device
IP address :: the name of a website, such as example.org | a set of rules for breaking data into pieces
TCP :: a set of rules for giving every device on the Internet a unique numeric address so that data can find it | a system of linked web pages
World Wide Web :: the worldwide system of connected networks that carries all kinds of data | a set of rules for sending electronic mail
bandwidth :: the time that one piece of data takes to travel from its sender to its receiver | the number of devices connected to a network
fault tolerance :: the ability of a system to handle more users without slowing down | the checking of a program for errors before it is released
redundancy :: the removal of repeated data from a file in order to make the file take up less space | the sending of every message twice to double its speed
parallel computing :: the running of the steps of a task one after another, in order, on a single processor | the use of two programs to check each other's work
distributed computing :: the use of one very powerful computer in a single place to do work that once needed many | the sharing of one file by many users
computing innovation :: any new machine, whether or not it relies on a program | an improvement in the speed or storage capacity of an existing piece of computer hardware
unintended consequence :: a feature that designers add to a product on purpose | a bug that stops a program from running
digital divide :: the difference in speed and storage between older computers and the newest ones on the market | the separation of a network into parts for security
computing bias :: an error that occurs when a number is too large to store | the preference of many users for one brand of device or one operating system over the others
targeted advertising :: the showing of exactly the same ads to every person who visits a site | the blocking of ads by software in a browser
digital footprint :: the amount of storage that a person's files take up | the physical space occupied by a data center
intellectual property :: physical equipment, such as computers, cables and servers, that a company owns and uses | ideas that belong to everyone and may be used freely
copyright :: a license that lets anyone copy, change and share a work without asking its creator | the right of the public to use a work after its creator has died
Creative Commons :: a law that forbids any copying or reuse of a work for a fixed number of years after it is made | a website where people post their photographs
open source :: software that may be used only by the company that wrote it | software that is given away at no cost but whose code is kept secret by its maker
open access :: research that only paying subscribers may read | the right of the police to read private messages and files without the owner's permission
plagiarism :: the reuse of another's work with full credit and permission | the selling of illegal copies of music or software
personally identifiable information :: data about a group of people from which no individual can be picked out | any data stored on a personal device
cookie :: a program that hides on a computer in order to damage its files or steal information from them | a message asking a user to reveal a password
encryption :: the shrinking of a file so that it takes less space | the checking of a user's identity with a password before any access is granted
symmetric key encryption :: a method in which one key scrambles a message and a second, private key is needed to unscramble it | a method in which a key is needed to scramble a message but not to unscramble it
public key encryption :: a method in which sender and receiver share one secret key that both scrambles and unscrambles a message, and must keep it from everyone else | a method in which a message is scrambled with the receiver's private key and unscrambled with a key anyone may know
certificate authority :: an organization that assigns numeric addresses and domain names to devices and sites on the Internet | a program that removes malware
multifactor authentication :: the requirement of a long password that must be changed at least once a month | the use of one password for many accounts
strong password :: a login secret that is short and easy to remember, such as a pet's name or a birth year | a password that is written down
phishing :: the secret recording of the keys a person presses in order to capture passwords and card numbers | the flooding of a website with traffic
keylogging :: an attempt to trick someone into giving up private information by sending a convincing fake message | the keeping of a record of logins
malware :: software that protects a computer by blocking harmful programs | hardware that has stopped working properly
rogue access point :: a website built to look exactly like a real one so that visitors will type their passwords into it by mistake | a computer that has been infected with a virus
program output :: data that a user or a sensor supplies to a program for it to work on | the instructions that a programmer types in order to create a program
program specification :: a description, written after a program is finished, of how its code works | the set of rules of the language in which a program is written
testing :: the writing of notes that explain to other people how a program works | the correcting of every error before a program has been run even once
modularity :: the joining of every part of a program into one long block of code | the ability of a program to run on many different kinds of computer
application program interface (API) :: a collection of ready-made procedures that can be imported into a new program | the screen through which a person gives a program its input and reads its output
decidable problem :: a problem for which no method can give a correct yes-or-no answer for every input | a problem that can be answered correctly only when its input is small
Internet :: a system of linked pages and files that browsers request from servers | a single network owned and run by one company, which decides who may join it
sequential computing :: a model in which a task is split into parts that run at the same time on several processors | a model in which a computer chooses at random which operation to carry out next
speedup :: the time a task takes when run in parallel divided by the time it takes when run sequentially | the number of processors that a computer uses to carry out a task
computer virus :: a mistake in a program's code that makes it give wrong answers | a program that scans a computer for harmful software and removes it
decryption :: the scrambling of data so that only someone who holds the key can read it | the guessing of a password by trying every possible one in turn
debugging :: the removal of comments and blank lines from a program to make it shorter | the writing of a program's code for the first time
computing device :: a program that controls the hardware of a computer | a set of instructions stored in a file, ready to be run
computing system :: a single machine that works entirely alone, with no connection to any other machine or network | the main program that manages a computer's memory and files
path :: the address that tells a network where a message is to be delivered | the single cable or wireless link that joins two devices that sit next to each other in a network
HTTP :: the language of angle-bracket tags in which the headings, text and layout of a web page are written | the numeric address that identifies a web server on the Internet
""")

WRONG["lit"] = concepts("""
sonnet :: a twelve-line poem in rhymed pairs of lines that closes on a repeated refrain | a poem of any length that praises one person, in irregular stanzas
blank verse :: rhymed lines of four stresses, as in most hymns | lines of no fixed length that rhyme only at a stanza's end
free verse :: poetry in a strict meter invented for one poem | poetry that keeps its rhymes but leaves out punctuation
couplet :: two lines that repeat the same words at a stanza's end | a pair of stanzas that share one pattern of rhymes
quatrain :: a line of four stresses | a poem of four stanzas
volta :: the first eight lines of a sonnet, which state its problem | the steady beat that runs through every line of a sonnet
enjambment :: the ending of a sentence exactly where a line of verse ends | the dropping of a syllable so that a line will fit its meter
caesura :: a strong pause at the end of a stanza | an extra syllable at the end of a line
iambic pentameter :: a line of five feet, each a stressed syllable followed by an unstressed one | a line of four feet, each an unstressed syllable followed by a stressed one
alliteration :: the repetition of one whole word at the start of successive lines | the repetition of final sounds at the ends of successive lines
assonance :: the repetition of consonant sounds at the ends of nearby words | the use of harsh, clashing sounds in nearby words
onomatopoeia :: a word spelled like another but sounded differently | a word whose meaning has changed over time
metaphor :: a comparison that sets two things side by side to show how they differ | a phrase that names a thing by one of its parts or belongings, such as “sail” for a ship
simile :: a comparison of two things that are alike in nearly every way | a flat statement that two unlike things are one and the same
personification :: giving the qualities of an animal to a human character | describing a person by outward appearance alone
conceit :: a brief, familiar comparison that readers no longer notice | a speaker's exaggerated pride in his or her own cleverness or wit
apostrophe :: a remark that a speaker makes privately to the reader and to no one else | an omission of words that the reader is left to supply
symbol :: an object that is described in close and loving detail for its own sake | a word used in place of another with nearly the same meaning
imagery :: language that states ideas abstractly | pictures printed beside a poem
hyperbole :: accidental error in a speaker's account | repeating a phrase for effect
understatement :: leaving the most important event out of a story | presenting something exactly as it is, in plain words
paradox :: a statement that is false and is meant to deceive the listener | a pair of opposite words set side by side, such as “cold fire”
allusion :: a false belief that a character holds about another | a long quotation printed at the head of a chapter
juxtaposition :: the use of a word in a place where it does not belong, for the sake of a joke or a surprise | the repeating of one sentence in two chapters
antithesis :: the statement of a rule, followed at once by a list of the exceptions to it | the telling of two unrelated stories in one book
motif :: the reason that a character has for acting as he or she does | the lesson that a story states in so many words at its end
ambiguity :: a slip of grammar that leaves a sentence with no meaning at all | a character's habit of putting off every decision that he or she has to make
verbal irony :: saying the same thing twice over, in different words, for the sake of emphasis | saying something false in the hope that it will be believed
first-person narrator :: a storyteller who addresses the reader throughout as “you” | a storyteller who happens to be the first character to appear in the story
omniscient narrator :: a storyteller inside the story who reports only what he or she sees | a storyteller who reports speech and action but no one's thoughts
third-person limited narration :: telling by a minor character who watches the main one closely from nearby | telling that covers only a few hours in the life of one character
unreliable narrator :: a storyteller who dies before the story is finished | a storyteller who admits to not knowing how the story ends
protagonist :: the character who tells the story | the most admirable character
antagonist :: the character who is punished or dies at a story's end | the character who secretly assists the central character
foil :: a character who defeats another's plans by cunning and trickery | a character who closely resembles another and comes to share the same fate
flashback :: a scene that leaps ahead to show what happens later | a summary of the plot given at the start of a chapter
foreshadowing :: a reminder of what happened earlier in the story | a full account of the ending, given at the start
in medias res :: the breaking off of a story before its main question has been settled | the telling of a story from its last event back to its first
conflict :: the scene in which the events of a story reach their highest and most exciting point | a mistake in a plot that its author has overlooked
stream of consciousness :: a speech in which a character explains his or her beliefs to other people, point by point | a story told in letters
narrative distance :: the length of time that a story covers, from its first event to its last | the coldness between two characters who have quarreled
epiphany :: a character's long-delayed punishment | a character's first entrance in a story
setting :: the order in which a story's events are told | the main problem that a story's characters face
tone :: the feeling that a reader is left with on finishing a work | the pitch of an actor's voice in speaking a given line
soliloquy :: a speech in which a character explains the plot so far to the others on stage | a song that one character performs between the acts of a play
aside :: a brief scene played before the curtain while the set is being changed | a brief remark that one character whispers to another, unheard by the audience
monologue :: a short exchange between two characters on stage | a speech delivered by several actors in unison
dialogue :: the summary printed before a play | the unspoken thoughts of a character
stage direction :: a line spoken to tell the audience where the scene is taking place | a note in the printed program that lists the actors and the parts they will play
dramatic irony :: a situation in which a character knows something the audience does not | a situation in which two characters each mistake the other's identity
tragedy :: a play in which every one of the major characters dies | a play that is based on events that really happened
comedy :: a play in which every scene is written chiefly to make the audience laugh aloud | a play that mocks a living public figure under an invented name
farce :: a humorous play built on witty talk among realistic characters | a serious play that is interrupted by one humorous scene near its end
tragic flaw :: the crime for which a villain is punished at the end | the stroke of bad luck that ruins a blameless hero
catharsis :: the moment near the end of a serious play when the hero at last sees the truth | the sudden reversal of fortune with which a hero's fall begins
comic relief :: a happy ending added to a work that seemed headed for disaster | a humorous work that makes fun of a well-known serious one
""")
