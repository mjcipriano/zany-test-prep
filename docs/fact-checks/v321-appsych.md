# AP Psychology against the current framework and against sources (28 December 2026)

Scope: every piece of the course: 148 table rows, 23 computed families, 309 new hand-written sets (425 questions) for
the official topics, 13 lessons and 3 free-response tasks. The reviews are in `content/reviews/log/appsych.jsonl`; this file says what the pages said.

## What was read

- **Course and Exam Description**, https://apcentral.collegeboard.org/media/pdf/ap-psychology-course-and-exam-description.pdf
  (cover: effective Fall 2025; file of 10 October 2025). Read in full text: the science practices, all 35 topics with their
  exclusion statements, the exam overview and the sample questions. Cited below by essential knowledge code (“2.3.A.3”) or skill (“2.C”).
- **Clarifications and Corrections** (October 2025), same folder, `…-clarifications.pdf`.
- **OpenStax *Psychology 2e***, the source text of the book (https://github.com/openstax/osbooks-psychology), searched locally for each
  term; the sentences that define or use it were read. Cited by section. No wording was taken.
- **Wikipedia**, the raw text of 124 pages. The lines about the claim were read, not the whole page.
- **Web search summaries** only, page not opened: walking by 18 months (CDC); infants and r/l (Kuhl and others; Tsushima and others);
  age of learning sign language (Newport 1990); patients in state hospitals (Congressional Record: 558,922 in 1955; 57,151 beds in 1998);
  hair cells (NIDCD); anti-anxiety medications and lithium levels; magnetic stimulation without anesthesia (NIMH).

## What the framework changed in the course

| Point | Framework | Before | Now |
|---|---|---|---|
| Signal detection theory | not mentioned anywhere | 12 questions and half a lesson screen | replaced by absolute thresholds (1.6.A.1): `threshold_curve`; framing (2.2.A.5) added: `framing_table` |
| Ions in the action potential | 1.3.B.1 names the resting potential, threshold, depolarization, the refractory period, all-or-none; the sodium-potassium pump is out of scope | “Sodium ions are rushing in” | the framework's terms |
| Names | emotional stability; facial-feedback hypothesis, “mixed results”; aversion therapies | neuroticism; facial feedback effect; aversive conditioning | the framework's names, with the textbook name of the first kept beside it |
| Emotion-focused coping | 5.1.D.2 lists medication aimed at reducing stressful emotional responses | “reducing stress with medication prescribed by a doctor” was offered as a wrong definition | replaced |
| Marijuana | 1.3.C.2.iii: a hallucinogen | not asked | not asked: textbooks often give it a class of its own |
| Chronosystem | “the individual's current stage of life” | not asked | the course's sense is used (W: changes over time in a life and in history) |
| Effect size | 0.2 and below small, 0.3 to 0.7 medium, 0.8 and up large | not asked | used as given; Cohen's usual marks are 0.2, 0.5 and 0.8 |
| Not to be tested | genotype and phenotype, glands other than the pituitary, dream theories of psychoanalysis, prenatal stages, pragmatics, psychosexual stages, Maslow's hierarchy, names of theories of emotion, timing names in conditioning (delayed, trace, simultaneous, backward) | | none of them is asked; the two theories of emotion that a question describes are not named |

## What reading the computed families changed

Draws of every tier were read, and most tiers were also solved by code; the review log says which rest on reading alone.

- `study_design`: some invented results contradicted what is known (a nap that slows people down, a breathing exercise that raises stress).
- `trait_profiles`: at the 50th percentile “scored lower than about 50% of people” was a second right answer.
- `age_designs`: the study that follows people showed reaction speed and reasoning staying level from 30 to 70, against 3.2.D.1 and 3.4.A.3. It now measures vocabulary, general knowledge, spelling and life satisfaction.
- `twin_table`: two disorders could be ranked either way, by difference or by ratio. The two now agree.
- `weber`: the proportions for line length and loudness were lowered to 3% and 5%. **From memory:** the two numbers were not confirmed on a page. They are data given in the question, not statements about people.

## Not looked up

- The invented studies: their numbers are made up, and their results were chosen to agree with the framework.
- Sets that cite “C” alone rest on the framework's own statement; no second page was read for them.

## Where sources differ

- Milgram, orders by telephone: Wikipedia has 21%, OpenStax 23%. The table uses 21%.
- Wernicke's aphasia: OpenStax calls the speech “sensible”; the course and Wikipedia do not (noted in `fact-scenes.md`).
- Facial feedback: 17 laboratories found no effect in 2016; a meta-analysis of 138 studies in 2019 found a small one. The question asks for “mixed support.”

## The 148 rows of the concept tables

Every row is in the framework. The third column is where else its definition was read; “docs/…” means an earlier check in this repository.

| Term | Framework | Also read | What it says |
|---|---|---|---|
| independent variable | 2.B | OpenStax 2.3 | set by the experimenter |
| dependent variable | 2.B | OpenStax 2.3 | what the researcher measures |
| operational definition | 2.B, 2.C | OpenStax 2.3 | exact description of how a variable is measured or set; changed: second situation reworded: it could also be read as naming the dependent variable |
| confounding variable | 2.B | OpenStax 2.3 | another factor that may cause the change; changed: a wrong definition repeated the definition of another term of the table; replaced |
| random assignment | 2.A, 2.B | OpenStax 2.3 | makes the groups alike at the start |
| random sampling | 2.B | OpenStax 2.3 | every member has an equal chance; changed: a wrong definition repeated the definition of another term of the table; replaced |
| case study | 2.A | OpenStax 2.2 | one person or a few, in depth |
| naturalistic observation | 2.A | OpenStax 2.2 | behavior in its natural setting |
| correlational study | 2.A, 2.C | OpenStax 2.3 | relation between variables, no cause shown; changed: a wrong definition repeated the definition of another term of the table; replaced |
| double-blind procedure | 2.B | OpenStax 2.3 | researchers and participants both blind |
| informed consent | 2.D | OpenStax 2.4 | told what to expect, then agrees; changed: a wrong definition repeated the definition of another term of the table; replaced |
| debriefing | 2.D | OpenStax 2.4 | full, honest information at the end; changed: a wrong definition repeated the definition of another term of the table; replaced |
| action potential | 1.3.B.1 | OpenStax 3.2 | all or none; changed: a wrong definition repeated the definition of another term of the table; replaced |
| neurotransmitter | 1.3.B.2 | OpenStax 3.2 | crosses the cleft and binds to receptors |
| reuptake | 1.3.B.1 | OpenStax 3.2 | pumped back into the releasing neuron; changed: second situation showed a drug that blocks reuptake; now shows reuptake itself |
| myelin sheath | 1.3.A.1 | OpenStax 3.2 | fatty insulation, faster signal; lost in multiple sclerosis |
| agonist | 1.3.C.1 | OpenStax 3.2 | mimics a neurotransmitter |
| antagonist | 1.3.C.1 | OpenStax 3.2 | blocks the receptor |
| sympathetic nervous system | 1.2.A.2.i | OpenStax 3.3 | prepares for stress; changed: a wrong definition repeated the definition of another term of the table; replaced |
| parasympathetic nervous system | 1.2.A.2.i | OpenStax 3.3 | relaxed, everyday functioning |
| somatic nervous system | 1.2.A.2.ii | OpenStax 3.3 | voluntary activity |
| endocrine system | 1.3.B.3 | OpenStax 3.5 | glands release hormones into the blood |
| hippocampus | 1.4.A.4 | OpenStax 3.4, 8.2 | learning and new memories; the case of H.M. |
| amygdala | 1.4.A.4 | OpenStax 8.2 | fear and fear memories; changed: a wrong definition repeated the definition of another term of the table; replaced |
| cerebellum | 1.4.A.3 | OpenStax 3.4 | balance, coordination, motor skills |
| hypothalamus | 1.4.A.4 | OpenStax 3.4, 3.5 | homeostasis; link to the pituitary; changed: a wrong definition repeated the definition of another term of the table; replaced |
| frontal lobe | 1.4.A.4.iv | OpenStax 3.4 | reasoning, planning, movement; changed: a wrong definition repeated the definition of another term of the table; replaced |
| occipital lobe | 1.4.A.4.i | OpenStax 3.4 | visual information |
| Broca's area | 1.4.A.5.i | OpenStax 3.4 | speech production, left hemisphere |
| Wernicke's area | 1.4.A.5.i | OpenStax 3.4 | speech comprehension |
| REM sleep | 1.5.A.3.ii | OpenStax 4.3 | eye movements, dreams, still muscles |
| circadian rhythm | 1.5.A.2 | OpenStax 4.1 | cycle of about 24 hours; jet lag |
| transduction | 1.6.A.1 | OpenStax 5.1 | stimulus energy to action potential |
| sensory adaptation | 1.6.A.2 | OpenStax 5.1 | less sensitive to what does not change |
| top-down processing | 2.1.A.1 | OpenStax 5.1 | driven by knowledge and expectation; changed: a wrong definition repeated the definition of another term of the table; replaced |
| bottom-up processing | 2.1.A.1 | OpenStax 5.1 | driven by sensory information; changed: a wrong definition repeated the definition of another term of the table; replaced |
| selective attention | 2.1.A.5.i | docs/fact-checks/fact-terms.md | the noisy party |
| perceptual set | 2.1.A.2 | docs/fact-checks.md | terms the glossaries lacked (v3.17.0) |
| availability heuristic | 2.2.A.4 | OpenStax 7.3 | judging by examples that come readily |
| representativeness heuristic | 2.2.A.4 | OpenStax 7.3 | judging by likeness to a type |
| confirmation bias | Practice 1.B, 4.2.B.1 | OpenStax 2.3, 12.5 | seeks support, ignores the rest |
| functional fixedness | 2.2.A.8 | OpenStax 7.3 | an object seen only in its usual use |
| framing | 2.2.A.5 | docs/fact-checks.md | terms the glossaries lacked (v3.17.0) |
| algorithm | 2.2.A.3 | OpenStax 7.3 | step-by-step instructions; changed: a wrong definition repeated the definition of another term of the table; replaced |
| insight | 3.9.B.1 | docs/fact-checks.md | terms the glossaries lacked (v3.17.0); changed: a wrong definition repeated the definition of another term of the table; replaced |
| mental set | 2.2.A.5 | OpenStax 7.3 | repeats what worked before; changed: a wrong definition was the definition of confirmation bias; replaced |
| encoding | 2.4.A.1 | OpenStax 8.1 | input of information; changed: a wrong definition repeated the definition of another term of the table; replaced |
| retrieval | 2.6.A.1 | OpenStax 8.1 | back into awareness; changed: a wrong definition repeated the definition of another term of the table; replaced |
| working memory | 2.3.A.3 | docs/fact-checks.md | terms the glossaries lacked (v3.17.0) |
| implicit memory | 2.3.A.1.ii | OpenStax 8.1 | not part of consciousness |
| episodic memory | 2.3.A.1.i | OpenStax 8.1 | events personally experienced; changed: a wrong definition repeated the definition of another term of the table; replaced |
| semantic memory | 2.3.A.1.i | OpenStax 8.1 | words, concepts, facts; changed: a wrong definition repeated the definition of another term of the table; replaced |
| chunking | 2.4.A.3 | OpenStax 8.4 | grouping, as in phone numbers |
| spacing effect | 2.4.A.4 | OpenStax 8.4 | study spread over time |
| proactive interference | 2.7.A.2 | OpenStax 8.3 | old hinders new |
| retroactive interference | 2.7.A.2 | OpenStax 8.3 | new hinders old |
| misinformation effect | 2.7.A.4 | OpenStax 8.3 | Loftus: smashed, broken glass |
| serial position effect | 2.4.A.5 | docs/fact-checks.md | second pass and v3.15.4; changed: a wrong definition repeated the definition of another term of the table; replaced |
| reliability | 2.8.B.2.iii | OpenStax 2.3 | consistent results; changed: a wrong definition repeated the definition of another term of the table; replaced |
| validity | 2.8.B.2.ii | OpenStax 2.3 | measures what it is supposed to; changed: a wrong definition repeated the definition of another term of the table; replaced |
| standardization | 2.8.B.2.i | OpenStax 7.5 | given consistently to a large sample, then normed |
| general intelligence | 2.8.A.1 | docs/fact-checks.md | terms the glossaries lacked (v3.17.0) |
| multiple intelligences | 2.8.A.1 (“multiple abilities”) | OpenStax 7.4 | Gardner's theory; changed: a wrong definition repeated the definition of another term of the table; replaced |
| fluid intelligence | 3.4.A.3 | OpenStax 7.4 | new problems; wanes with age (CED); changed: a wrong definition repeated the definition of another term of the table; replaced |
| crystallized intelligence | 3.4.A.3 | OpenStax 7.4 | acquired knowledge; fairly stable (CED); changed: a wrong definition repeated the definition of another term of the table; replaced |
| stereotype threat | 2.8.B.3 | docs/fact-checks.md | v3.17.0: may lower performance |
| growth mindset | 2.8.D.2 | docs/fact-checks.md | v3.17.0 |
| Flynn effect | 2.8.C.1 | OpenStax 7.5 | scores rose over generations |
| object permanence | 3.4.A.1.i | OpenStax 9.2 | things exist when hidden |
| conservation | 3.4.A.1.ii | OpenStax 9.2 | same amount in another shape; changed: a wrong definition repeated the definition of another term of the table; replaced |
| egocentrism | 3.4.A.1.ii | OpenStax 9.2 | cannot take another's view |
| assimilation | 2.2.A.2, 3.4.A.1 | OpenStax 9.2 | fits the old schema |
| accommodation | 2.2.A.2, 3.4.A.1 | OpenStax 9.2 | changes the schema; changed: a wrong definition repeated the definition of another term of the table; replaced |
| secure attachment | 3.6.A.3 | OpenStax 9.3 | caregiver as a safe base |
| authoritative parenting | 3.6.A.2 | OpenStax 9.3 | reasonable demands, warmth; changed: a wrong definition repeated the definition of another term of the table; replaced |
| authoritarian parenting | 3.6.A.2 | OpenStax 9.3 | obedience, little warmth |
| identity versus role confusion | 3.6.A.6 | OpenStax 9.2 | ages 12 to 18 |
| critical period | 3.2.B.4 | docs/fact-checks/fact-scenes.md | Genie; covered eyes in kittens |
| scaffolding | 3.4.A.2 | docs/fact-checks.md | terms the glossaries lacked (v3.17.0) |
| theory of mind | 3.4.A.1.ii | docs/fact-checks.md | v3.15.4: OpenStax section page; changed: a wrong definition repeated the definition of another term of the table; replaced |
| classical conditioning | 3.7.A.2 | OpenStax 6.2 | neutral stimulus paired with one that works; changed: a wrong definition repeated the definition of another term of the table; replaced |
| extinction | 3.7.A.2.iii | OpenStax 6.2 | response fades without the unconditioned stimulus; changed: a wrong definition repeated the definition of another term of the table; replaced |
| stimulus generalization | 3.7.A.2.iv | OpenStax 6.2 | similar stimuli too |
| stimulus discrimination | 3.7.A.2.iv | OpenStax 6.2 | one stimulus and not others |
| positive reinforcement | 3.8.A.2 | OpenStax 6.3 | something added, behavior up |
| negative reinforcement | 3.8.A.2 | OpenStax 6.3 | something removed, behavior up |
| positive punishment | 3.8.A.2 | OpenStax 6.3 | something added, behavior down |
| negative punishment | 3.8.A.2 | OpenStax 6.3 | something removed, behavior down; changed: a wrong definition (“no longer paying attention to it”) could be defended as taking away something desirable; replaced |
| variable-ratio schedule | 3.8.A.5.ii | OpenStax 6.3 | unpredictable number; gambling |
| fixed-interval schedule | 3.8.A.5.ii | OpenStax 6.3 | after a set time |
| observational learning | 3.9.A.1 | OpenStax 6.4 | watching a model |
| latent learning | 3.9.B.2 | OpenStax 6.3 | shown only when there is a reason |
| fundamental attribution error | 4.1.A.3 | OpenStax 12.1 | character over situation |
| self-serving bias | 4.1.A.3 | OpenStax 12.1 | credit for success, circumstances for failure |
| cognitive dissonance | 4.2.B.2 | OpenStax 12.3 | discomfort when act and belief clash |
| conformity | 4.3.A.4 | OpenStax 12.4 | going along with the group; changed: a wrong definition repeated the definition of another term of the table; replaced |
| obedience | 4.3.A.5 | OpenStax 12.4 | demand of an authority |
| foot-in-the-door technique | 4.3.A.3.ii | OpenStax 12.3 | small request, then a large one |
| social facilitation | 4.3.B.3 | OpenStax 12.4 | easy or well-known tasks; changed: a wrong definition repeated the definition of another term of the table; replaced |
| social loafing | 4.3.B.2 | OpenStax 12.4 | less effort when work is pooled |
| groupthink | 4.3.B.2 | OpenStax 12.4 | opinions bent toward consensus; changed: a wrong definition repeated the definition of another term of the table; replaced |
| bystander effect | 4.3.C.2 | OpenStax 12.6 | witnesses do not step in |
| group polarization | 4.3.B.2 | OpenStax 12.4 | original attitude grows stronger |
| in-group bias | 4.2.A.2 | OpenStax 12.5 | preference for one's own group |
| conscientiousness | 4.5.B.2 | OpenStax 11.7 | organized, goal-directed |
| extraversion | 4.5.B.2 | OpenStax 11.7 | sociable, outgoing |
| emotional stability | 4.5.B.2 | OpenStax 11.7 | the other end of neuroticism; changed: was “neuroticism”; the course names the trait by its other end |
| projection | 4.4.A.2 | OpenStax 11.2 | own feelings seen in others |
| displacement | 4.4.A.2 | OpenStax 11.2 | a safer target |
| rationalization | 4.4.A.2 | OpenStax 11.2 | a justifying excuse |
| self-efficacy | 4.5.A.1 | OpenStax 10.1, 11.4 | belief in one's ability |
| intrinsic motivation | 4.6.A.2 | OpenStax 10.1 | for its own satisfaction; changed: a wrong definition repeated the definition of another term of the table; replaced |
| extrinsic motivation | 4.6.A.2 | OpenStax 10.1 | for a reward from outside |
| drive-reduction theory | 4.6.A.1 | OpenStax 10.1 | need, drive, balance restored |
| facial-feedback hypothesis | 4.7.A.1 | OpenStax 10.4 | expressions influence emotions; mixed results (CED); changed: was “facial feedback effect”; called a hypothesis, as in the course, and the first situation no longer gives a result that later studies did not repeat |
| display rules | 4.7.B.2 | OpenStax 10.4 | cultural standards for showing emotion |
| general adaptation syndrome | 5.1.C.1 | OpenStax 14.1 | alarm, resistance, exhaustion |
| problem-focused coping | 5.1.D.1 | OpenStax 14.4 | changes the stressor |
| emotion-focused coping | 5.1.D.2 | OpenStax 14.4 | manages the reaction; changed: a wrong definition (“reducing stress with medication prescribed by a doctor”) was a right one by essential knowledge 5.1.D.2; replaced |
| learned helplessness | 3.8.A.4 | docs/fact-checks.md | v3.15.4: OpenStax 14.4 |
| internal locus of control | 4.1.B | OpenStax 11.4 | own efforts decide |
| external locus of control | 4.1.B | OpenStax 11.4 | outside forces decide |
| eustress | 5.1.B.2 | OpenStax 14.1 | good stress |
| tend-and-befriend response | 5.1.C.2 | Wikipedia: Tend and befriend | caring and seeking company under threat |
| resilience | 5.2.A.1 | docs/fact-checks/fact-terms.md | W: Psychological resilience |
| gratitude | 5.2.B.1 | docs/fact-checks/fact-terms.md | link with well-being; three good things |
| generalized anxiety disorder | 5.4.E.1.v | OpenStax 15.4 | lasting worry without one trigger; changed: a wrong definition repeated the definition of another term of the table; replaced |
| panic disorder | 5.4.E.1.iii | OpenStax 15.4 | recurrent unexpected attacks |
| specific phobia | 5.4.E.1.i | OpenStax 15.4 | one object or situation |
| obsessive-compulsive disorder | 5.4.F.1 | OpenStax 15.5 | unwanted thoughts, repeated acts |
| posttraumatic stress disorder | 5.4.H.1 | OpenStax 15.6 | flashbacks, avoidance |
| major depressive disorder | 5.4.C.1 | OpenStax 15.7 | at least two weeks |
| bipolar disorder | 5.4.D.1 | OpenStax 15.7 | mania and depression |
| schizophrenia | 5.4.B.1 | OpenStax 15.8 | delusions, hallucinations, disorganized speech |
| dissociative identity disorder | 5.4.G.1 | OpenStax 15.9 | two or more identities, memory gaps; changed: a wrong definition repeated the definition of another term of the table; replaced |
| antisocial personality disorder | 5.4.J.1.ii | OpenStax 15.11 | disregard for others, no remorse |
| psychodynamic therapy | 5.5.D.1 | OpenStax 16.2 | unconscious conflicts, early experience; changed: a wrong definition repeated the definition of another term of the table; replaced |
| person-centered therapy | 5.5.D.5 | OpenStax 16.2 | Rogers: acceptance, client leads |
| active listening | 5.5.D.5 | OpenStax 16.2 | acknowledges, restates, clarifies |
| systematic desensitization | 5.5.D.3 | OpenStax 16.2 | relaxation with rising fear |
| aversion therapy | 5.5.D.3 | OpenStax 16.2 | unpleasant stimulus paired with the behavior; changed: was “aversive conditioning”; the course says aversion therapies |
| token economy | 5.5.D.3 | OpenStax 16.2 | tokens exchanged for rewards; changed: a wrong definition repeated the definition of another term of the table; replaced |
| cognitive therapy | 5.5.D.2 | OpenStax 16.2 | thoughts lead to distress; changed: a wrong definition repeated the definition of another term of the table; replaced |
| cognitive-behavioral therapy | 5.5.D.4 | OpenStax 16.2 | thoughts and behavior |
| antidepressant drugs | 5.5.G.1 | OpenStax 16.2 | SSRIs and others |
| antipsychotic drugs | 5.5.G.1 | OpenStax 16.2 | block dopamine; changed: a wrong definition repeated the definition of another term of the table; replaced |
| group therapy | 5.5.E | OpenStax 16.3 | several clients with shared problems |
| placebo effect | 2.B | OpenStax 2.3 | expectation changes the outcome |

## The new sets

C: the Course and Exam Description. O: OpenStax. W: Wikipedia. S: a search summary only. The studies shown as a
report or a table are invented and say so on screen, except Milgram's, which is credited. Short questions refer to a few real
studies without a name; their sources are in the table (cloth-or-milk, teach-a-child-to-fear, edge-of-the-glass, smile-study-repeated,
all-the-worlds-sounds, late-signers, raccoon-and-coins).

| Set | Basis |
|---|---|
| phone-on-the-desk | C 2.B operational definition, blinding, random sampling; O 2.3 blind scorer, convenience samples |
| volunteers-and-happiness | C 2.C directionality and third variable problems; O 2.3 a correlation does not show cause |
| crosswalk-count | C 2.A naturalistic observation; O 2.2 several observers compared: inter-rater reliability |
| two-reading-programs | C 3.B standard deviation, skew, regression toward the mean; W Regression toward the mean: an extreme sample is likely to be followed by one closer to the mean |
| falsifiable-hypothesis | C 2.B the hypothesis has to be falsifiable; O 2.1 falsifiable: able to be shown incorrect |
| many-studies-at-once | C 2.A meta-analysis among the non-experimental methods; O 4.1 a study that combines the results of many related studies |
| likert-or-interview | C 2.B, 2.C structured interviews are qualitative, Likert scales quantitative |
| wording-of-a-survey | C 2.C wording that leads to social desirability bias |
| gym-door-sample | C 2.B convenience sampling, sampling bias; O 2.3 convenience samples |
| who-knows-the-pill | C 2.B single-blind, double-blind, experimenter bias; O 2.3 single-blind and double-blind |
| ten-year-olds-agree | C 2.D informed consent and informed assent; O 2.4 a parent or guardian signs for participants under 18 |
| who-approves-first | C 2.D institutional review, human and non-human animals; O 2.4 review boards |
| actor-in-the-room | C 2.D deception, confederates, debriefing; O 2.4 full debriefing after deception |
| stay-or-lose-it | O 2.4 participation can be stopped at any time without penalty; C 2.D |
| same-study-again | C 2.B conclusions evolve through peer review and replication |
| i-knew-it | O 7.3 hindsight bias: an event seems predictable afterward; C 1.B |
| ninety-percent-sure | C 1.B overconfidence, with a sample activity on confidence and accuracy; W Overconfidence effect: subjective confidence greater than objective accuracy |
| two-humps | C 3.B bimodal distribution |
| two-explanations-of-shyness | C 5.3.B.2, 5.3.B.5, 5.3.B.7, 5.3.B.8 what each perspective looks at |
| perspective-on-a-choice | C 1.1.A.2 the evolutionary perspective |
| twins-raised-apart | C 1.1.A.3 twin, family and adoption studies; O 7.6 twins reared apart |
| adopted-child-resembles | C 1.1.A.3; O 9.1, 15.8 adopted children compared with both sets of parents |
| height-of-the-corn | C 1.1.A.1 heredity and environment interact; W Human height: poor nutrition and health hold growth back; height as a measure of welfare |
| fear-of-snakes | C 1.1.A.2 natural selection shapes behavior, 3.7.A.4 biological preparedness; W Preparedness (learning): fears of snakes more common than fears of modern dangers that injure more often |
| misuse-of-selection | C 1.1.A.2 eugenics: principles of evolution used to discriminate; W Eugenics: aimed at the “genetic quality” of a population by excluding groups |
| runs-in-the-family | C 1.1.A.3; O 15.8 families share genes and environment, so adoption studies are used |
| music-lessons-and-genes | C 1.1.A.1 heredity and environment interact |
| hand-on-the-stove | C 1.3.A.2 the reflex arc in the spinal cord; O 3.4 withdrawal from a hot object, without the brain |
| order-of-the-reflex | C 1.3.A.2 sensory neurons, motor neurons, interneurons; W Reflex arc: sensory neurons synapse in the spinal cord |
| brain-and-cord | C 1.2.A.1 brain and spinal cord; O 3.3 |
| nerve-disorders | C 1.3.B.1 multiple sclerosis, myasthenia gravis; O 3.2 loss of myelin; W Myasthenia gravis: antibodies block acetylcholine receptors; drooping eyelids |
| brake-of-the-brain | C 1.3.B.2 inhibitory messages; O 4.5 GABA has a quieting effect, agonists treat anxiety |
| learning-needs-it | C 1.3.B.2, 2.3.A.2; O 3.2 glutamate: memory and learning; W Long-term potentiation: a lasting increase in synaptic strength |
| runners-pain | O 3.2 endorphins: pain, pleasure; W Substance P: associated with pain |
| hunger-hormones | C 4.6.B.1.i ghrelin and leptin, through the hypothalamus; W Ghrelin: the hunger hormone, from the stomach; W Leptin: from fat cells, a signal of energy status |
| screens-at-night | O 4.1 melatonin is released in darkness and inhibited by light |
| newborn-and-parent | W Oxytocin: social bonding, childbirth and the period after; C 1.3.B.3 |
| four-kinds-of-drug | C 1.3.C.2 the four classes and their examples; O 4.5 alcohol is a depressant |
| cocaine-and-dopamine | C 1.3.C.1 reuptake inhibitors, 1.3.C.2.i cocaine a stimulant; W Cocaine: inhibits the reuptake of dopamine |
| more-for-the-same | C 1.3.C.3 tolerance, addiction, withdrawal; O 4.5 more of the drug for the same effect; caffeine a stimulant |
| cells-that-support | C 1.3.A.1 glial cells: structure, insulation, waste transport; O 3.2 |
| stronger-touch | C 1.3.B.1 the all-or-none principle; O 3.2; W Neural coding: as a stimulus grows stronger, the rate of action potentials rises |
| split-brain-spoon | C 1.4.A.5 split-brain research and the visual fields; O 3.4; W Split-brain: objects in the left hand cannot be named |
| breathing-center | C 1.4.A.1 brain stem and medulla: breathing and heart rate; O 3.4 |
| wakes-the-cortex | C 1.4.A.2 reticular activating system: alertness; W Reticular formation: regulates wakefulness |
| relay-station | O 3.4 the thalamus is a sensory relay; C 1.6.D.1 smell is not processed first in the thalamus |
| map-of-touch | C 1.4.A.4.iii, 1.4.A.5.ii somatosensory cortex, contralateral organization; O 3.4 |
| sounds-and-words | C 1.4.A.4.ii temporal lobes; O 3.4 |
| stroke-and-recovery | C 1.4.A.6 plasticity, 1.4.A.5.i; O 3.4 Broca's area; O 2.2 a case study does not generalize |
| when-or-where | O 3.4 EEG accurate within milliseconds, fMRI follows blood flow; C 1.4.A.7 |
| reward-center | C 1.4.A.2 the brain's reward center; W Brain stimulation reward: rats return to where they receive it; habits like those for food |
| face-of-emotion | O 8.2 the amygdala: fear and fear memories; C 1.4.A.4 |
| shift-workers | C 1.5.A.2 shift work and jet lag disrupt the rhythm, 1.5.A.6 effects on performance; O 4.1 |
| falling-sensation | C 1.5.A.3.i hypnagogic sensations on entering stage 1; W Hypnagogia: sensations on the way into sleep |
| paradoxical-sleep | C 1.5.A.3.ii; O 4.3 high brain activity and lack of muscle tone |
| after-a-week-without-rem | C 1.5.A.3.ii REM rebound; O 4.3 |
| theories-of-dreams | C 1.5.A.4; O 4.3 activation-synthesis, Hobson |
| sleep-clinic | C 1.5.A.6 the listed disorders; O 4.4 narcolepsy, REM sleep behavior disorder, apnea, sleepwalking in slow-wave sleep |
| sleep-and-the-piano | C 1.5.A.5 consolidation and restoration; O 4.2 |
| cannot-sleep | C 1.5.A.6; O 4.4 insomnia |
| color-and-afterimage | C 1.6.B.4 trichromatic and opponent-process theories, dichromatism; O 5.3; W Dichromacy: two working kinds of cone |
| stars-at-night | O 5.3 cones crowd in the fovea, rods elsewhere, rods for low light; C 1.6.B.3 |
| hole-in-the-picture | C 1.6.B.1; O 5.3 the visual system fills in the blind spot |
| reading-glasses | C 1.6.B.2 accommodation, nearsighted and farsighted; W Accommodation (vertebrate eye): the lens changes shape |
| which-ear-first | C 1.6.C.3; W Sound localization: differences in time and level between the ears |
| two-kinds-of-hearing-loss | C 1.6.C.4; O 5.4 conductive: eardrum or small bones; sensorineural: from the cochlea on, after loud noise; S human hair cells that noise has destroyed are not replaced |
| place-on-the-membrane | C 1.6.C.2; O 5.4 temporal theory for low tones, place cues for high ones; W Volley theory: groups of neurons fire in turn |
| cold-and-tasteless | C 1.6.D.2, 1.6.D.4; O 5.5 flavor is taste and smell together |
| too-bitter-for-her | C 1.6.D.3 number of taste receptors; W Supertaster |
| smell-takes-a-shortcut | C 1.6.D.1 the only sense not processed first in the thalamus |
| numbers-in-color | C 1.6.A.3; W Synesthesia: one pathway leads to experiences in another; not listed as a disorder |
| knows-the-voice | C 1.6.B.5; W Prosopagnosia |
| sees-without-seeing | C 1.6.B.5; W Blindsight: people respond to what they do not consciously see |
| rub-the-elbow | C 1.6.F.1; W Gate control theory: input that is not painful closes the gates |
| the-missing-hand | C 1.6.F.1 phantom limb sensation; W Phantom limb |
| lights-out-on-the-ferry | C 1.6.G.1, 1.6.G.2; O 5.5 vestibular sense and kinesthesia |
| hot-from-warm-and-cold | C 1.6.E.1 hot: warm and cold receptors together; W Thermal grill illusion |
| road-in-the-painting | C 2.1.B.2 the five monocular cues; O 5.3 linear perspective, interposition |
| thread-the-needle | C 2.1.B.1; O 5.3 a slightly different view in each eye |
| groups-of-dots | C 2.1.A.4; O 5.6 proximity |
| broken-circle | C 2.1.A.4; O 5.6 closure |
| faces-or-vase | C 2.1.A.4; O 5.6 figure and ground, the vase and the faces |
| white-shirt-at-dusk | C 2.1.B.3 perceptual constancies |
| arrow-of-lights | C 2.1.B.4 apparent movement |
| the-new-clerk | C 2.1.A.5.ii change blindness; W Change blindness |
| name-across-the-room | C 2.1.A.5.i the cocktail party effect |
| thirteen-or-b | C 2.1.A.1, 2.1.A.3 expectation and context; O 5.1 |
| two-readings-of-a-gesture | C 2.1.A.2, 2.1.A.3 schemas and cultural experience |
| concert-in-the-storm | C 2.2.A.6; W Sunk cost: a cost that cannot be recovered |
| six-heads-in-a-row | C 2.2.A.6; W Gambler's fallacy |
| best-example-of-a-bird | C 2.2.A.1 prototypes; W Prototype theory: some members of a category are more central than others; the robin is typical of birds, the penguin is not |
| yellow-then-fruit | C 2.2.A.5 priming; W Priming (psychology) |
| uses-for-a-parking-lot | C 2.2.A.8; W Divergent thinking |
| planning-the-party | C 2.2.A.7, 1.4.A.4.iv executive functions and the frontal lobes; W Executive functions |
| old-schema-new-app | C 2.2.A.2 assimilation and accommodation |
| news-of-burglaries | C 2.2.A.4; O 7.3 the availability heuristic |
| three-questions-about-a-word | C 2.3.A.5 structural, phonemic, semantic; W Levels of processing model |
| three-stores | C 2.3.A.4 |
| sparkler-in-the-dark | C 2.3.A.4; W Iconic memory: less than a second; W Echoic memory: a few seconds |
| two-things-at-once | C 2.3.A.3; W Baddeley's model of working memory: the loop deals with sound, the sketchpad with images |
| call-at-noon | C 2.3.A.1.iii; W Prospective memory |
| tie-a-shoe | C 2.3.A.1.ii; W Procedural memory |
| synapses-that-strengthen | C 2.3.A.2; W Long-term potentiation |
| lunch-and-lecture | C 2.3.A.4 automatic and effortful processing; O 8.1 automatic: time, space, frequency |
| rooms-of-the-house | C 2.4.A.2; W Method of loci |
| animals-in-a-tree | C 2.4.A.3 categories and hierarchies |
| grocery-list-without-paper | C 2.4.A.5 primacy and recency |
| two-kinds-of-rehearsal | C 2.5.A.2; O 8.4 elaborative rehearsal |
| before-or-after-the-crash | C 2.5.A.4; O 8.3 retrograde and anterograde amnesia |
| no-memory-of-being-two | C 2.5.A.4; W Childhood amnesia: before the age of three to four |
| which-memory-fails-first | C 2.5.A.4; W Alzheimer's disease: recent events first, procedural memory less affected |
| every-day-since-1998 | C 2.5.A.3; W Hyperthymesia: overwhelmingly autobiographical |
| how-much-how-long | C 2.5.A.1; O 8.1 short-term storage lasts 15 to 30 seconds |
| under-water-and-on-land | C 2.6.A.2; W Context-dependent memory |
| essay-or-choice | C 2.6.A.1; O 8.1 recall and recognition |
| sad-day-sad-memories | C 2.6.A.2 mood-congruent memory |
| tired-both-times | C 2.6.A.2; W State-dependent memory |
| test-or-reread | C 2.6.A.3 testing effect and metacognition; W Testing effect: restudied words ahead at once, tested words later |
| on-the-tip-of-the-tongue | C 2.7.A.2; W Tip of the tongue |
| elevator-buttons | C 2.7.A.2 encoding failure; O 8.3 |
| who-told-me-that | C 2.7.A.4; W Source amnesia |
| balloon-ride | C 2.7.A.4; W Imagination inflation; O 8.3 false memories by suggestion |
| kept-out-of-mind | C 2.7.A.3; W Repression (psychoanalysis): debated; trauma more often strengthens memories |
| a-test-for-bus-drivers | C 2.8.B.2.ii, 2.8.B.2.iii construct and predictive validity, test-retest and split-half reliability; O 2.3 a reliable tool need not be valid |
| end-of-course-or-future | C 2.8.D.1 achievement and aptitude tests |
| test-of-worry | C 2.8.B.2; W Construct validity |
| words-that-some-children-know | C 2.8.B.3 socio-culturally responsive tests |
| worry-and-lift | C 2.8.B.3 stereotype threat and stereotype lift; W Stereotype threat |
| spread-inside-the-group | C 2.8.C.2 more variation within groups than between |
| scores-that-closed-doors | C 2.8.C.3 used to limit jobs, military ranks, schools and immigration; W Carl Brigham: the army tests of World War I, used for control of immigration, had not taken into account that the first language of some was not English (his own retraction, 1930) |
| grandparents-scores | C 2.8.C.1 better health care, nutrition, socioeconomic status; O 7.5 the Flynn effect |
| two-messages | C 2.8.D.2 fixed and growth mindset |
| ten-years-of-shyness | C 3.1.A.1, 3.1.B; O 2.2 attrition in longitudinal research |
| three-ages-one-week | C 3.1.B; O 2.2 cross-sectional research and cohorts |
| ladder-or-ramp | C 3.1.A.1; O 9.1 continuous and discontinuous development |
| which-design-for-which-question | C 3.1.B; O 2.2 |
| alcohol-before-birth | C 3.2.A.1; O 9.3 alcohol the teratogen, lasting problems |
| cheek-and-mouth | C 3.2.B.2; O 9.3 the rooting reflex |
| edge-of-the-glass | C 3.2.B.3; W Visual cliff: glass over a drop, mothers calling, infants of 6 to 14 months |
| sit-before-walk | C 3.2.B.1 same order, varying timing; S CDC checklist by 18 months: walks without holding on |
| pea-and-ball | C 3.2.B.1; O 9.3 fine and gross motor skills |
| goslings-behind-the-farmer | C 3.2.B.4; W Imprinting (psychology): the first suitable moving stimulus, hours after hatching |
| ages-of-puberty | C 3.2.C.1; O 9.3 the spurt begins about two years earlier in girls |
| what-slows-with-age | C 3.2.D.1, 3.4.A.3 |
| toys-for-the-baby | C 3.3.A sex and gender influence socialization |
| sex-gender-role | C 3.3.A, 3.6.A.8; O 10.3 gender identity, sexual orientation; W Gender role: norms for behavior by gender, varying by culture |
| boys-who-cook | C 3.3.A; O 9.3 children learn gender roles in play |
| same-job-two-countries | C 3.3.A; W Gender role: differs between cultures |
| volunteers-from-a-support-center | C 3.3 with skill 2.C sampling |
| family-acceptance | C 3.3 with skill 2.C a correlation does not show cause |
| two-different-things | O 10.3 gender identity: one's sense of being male, female, neither, both or another; sexual orientation: attraction to others; C 3.6.A.8 |
| banana-telephone | C 3.4.A.1.ii mental symbols, pretend play; O 9.2 |
| the-sun-is-tired | C 3.4.A.1.ii animism |
| juice-and-riddles | C 3.4.A.1.ii to iv; O 9.2 conservation, reversibility, formal operations |
| just-out-of-reach | C 3.4.A.2 zone of proximal development and scaffolding |
| lost-on-the-way-home | C 3.4.A.3 dementia; W Dementia: more than normal aging, interferes with daily life |
| two-kinds-of-smart | C 3.4.A.3; O 7.4 |
| where-will-max-look | C 3.4.A.1.ii theory of mind; W Sally–Anne test: children under four mostly give the wrong answer |
| first-words-first-sentences | C 3.5.B.1 cooing, babbling, one word, telegraphic speech, overgeneralization, gestures; O 7.2 |
| cat-and-bat | C 3.5.A.1; O 7.2 phonemes |
| count-the-meaning-units | C 3.5.A.1; O 7.2 morphemes |
| dog-bites-man | C 3.5.A.1; O 7.2 syntax and semantics |
| a-sentence-never-heard | C 3.5.A.1 generative |
| why-dog-is-perro | C 3.5.A.1 arbitrary, shared symbols |
| all-the-worlds-sounds | S infants in Japan and the United States tell r from l equally at 6 to 8 months; by 10 to 12 months Japanese infants decline and American infants improve; O 7.2 by one year only the phonemes of their own language |
| late-signers | S Newport 1990: late learners of ASL score below native signers on grammar; S Mayberry 1993: among 86 deaf adults, those who acquired ASL as a first language did less well the later they began; C 3.2.B.4 critical or sensitive periods for language |
| recordings-of-toddlers | C 2.D confidentiality and consent |
| rosas-world | C 3.6.A.1 the five systems as the course defines them; W Ecological systems theory |
| the-strange-room | C 3.6.A.3; O 9.3 secure, avoidant, resistant, disorganized; temperament; W Strange situation: shares vary by culture |
| cloth-or-milk | C 3.6.A.3.ii; O 9.3 Harlow; W Harry Harlow: many of the experiments are now considered unethical |
| side-by-side-with-blocks | C 3.6.A.4.i parallel and pretend play; W Parallel play |
| everyone-saw-the-stain | C 3.6.A.4.ii; W Imaginary audience |
| wont-happen-to-me | C 3.6.A.4.ii; W Personal fable: unique, invulnerable |
| late-at-thirty | C 3.6.A.5.i the social clock |
| not-quite-an-adult | C 3.6.A.5.i emerging adulthood in some cultures; O 9.3 emerging adulthood |
| four-students-four-futures | C 3.6.A.8; W James Marcia: the four identity statuses |
| i-can-do-it-myself | C 3.6.A.6; O 9.2 Erikson's stages and ages |
| mentor-at-fifty | C 3.6.A.6; O 9.2 |
| looking-back-at-eighty | C 3.6.A.6; O 9.2 |
| no-rules-at-home | C 3.6.A.2; O 9.3 permissive parents |
| strict-and-doing-well | C 3.6.A.2 effects differ between cultures; O 9.3 authoritarian parenting as beneficial in some groups |
| hard-childhoods | C 3.6.A.7 ACEs, sociocultural differences |
| the-dentists-drill | C 3.7.A.2; O 6.2 |
| fear-by-order | C 3.7.A.2.ii the order matters |
| light-then-tone | C 3.7.A.2.v; O 6.2 higher-order conditioning |
| the-bad-shrimp | C 3.7.A.4 one-trial learning, preparedness; O 6.2; W Conditioned taste aversion: a single trial and a long delay |
| clock-in-the-guest-room | C 3.7.A.5; W Habituation |
| rabbit-and-cookies | C 3.7.A.3 counterconditioning; O 16.2 Mary Cover Jones, the rabbit and the snack |
| bell-again-after-a-week | C 3.7.A.2.iii; O 6.2 spontaneous recovery |
| teach-a-child-to-fear | W Little Albert experiment: steel bar and hammer, results of 1920, fear not removed, the mother not fully informed; O 6.2 |
| teaching-a-dog-to-spin | C 3.8.A.3; O 6.3 shaping |
| what-money-is | C 3.8.A.2; O 6.3 primary and secondary reinforcers |
| raccoon-and-coins | C 3.8.A.3; W Instinctive drift: raccoons taught to drop money in a slot |
| lucky-socks | C 3.8.A.4 superstitious behavior |
| which-habit-lasts | C 3.8.A.5; O 6.3 partial reinforcement resists extinction |
| only-when-grandma-is-there | C 3.8.A.2 discrimination in operant conditioning |
| watching-a-sister-pay | C 3.9.A.1 vicarious conditioning; O 6.4 vicarious punishment |
| who-to-copy | C 3.9.A.1 the more similar the model |
| box-and-stick | C 3.9.B.1 insight learning |
| knows-the-mall | C 3.9.B.2; O 6.3 latent learning and cognitive maps |
| symbols-on-the-screen | C 4.1.C.1; W Mere-exposure effect |
| trips-and-reasons | C 4.1.A.3; W Actor–observer asymmetry |
| inside-or-outside | C 4.1.A.1; O 12.1 |
| two-ways-to-lose-a-job | C 4.1.A.2; W Explanatory style: personal, permanent, pervasive |
| late-bloomers | C 4.1.C.2; W Pygmalion effect: teachers' expectations and pupils' performance |
| faster-runner | C 4.1.C.3; W Social comparison theory: upward and downward |
| raise-of-three-percent | C 4.1.C.3 relative deprivation |
| luck-or-work | C 4.1.B; O 11.4 |
| essay-for-the-fee | C 4.2.B.2; O 12.3 cognitive dissonance |
| they-had-it-coming | C 4.2.A.2; W Just-world fallacy |
| they-are-all-the-same | C 4.2.A.2; W Out-group homogeneity |
| eating-with-hands | C 4.2.A.2; W Ethnocentrism |
| hiring-test | C 4.2.A.1, 4.2.A.2; O 12.5 stereotype, prejudice, discrimination |
| the-cold-cure | C 4.2.B.1; W Belief perseverance |
| saves-mental-effort | C 4.2.A.1 stereotypes reduce cognitive load |
| one-saturday | C 4.3.A.3.ii; W Door-in-the-face technique: reciprocal concessions |
| the-dot-that-moves | C 4.3.A.2; O 12.4 normative and informational influence |
| doctor-in-the-ad | C 4.3.A.3.i; O 12.3; W Elaboration likelihood model |
| good-looking-candidate | C 4.3.A.3.i; W Halo effect |
| the-learner-in-the-next-room | O 12.4 65%, same room 40%, by phone 23%; W Milgram experiment: 65%, same room 40%, by telephone 21%, begun in 1961, signs of tension; C 4.3.A.5 |
| masks-in-the-crowd | C 4.3.B.2; W Deindividuation |
| everyone-thinks-as-i-do | C 4.3.B.4; W False consensus effect |
| two-crews-one-flood | C 4.3.B.5; W Superordinate goals |
| too-many-fishing-boats | C 4.3.B.5; W Social trap |
| whose-credit | C 4.3.B.1; O 12.1 individualistic and collectivistic cultures |
| worn-out-nurse | C 4.3.B.6; W Occupational burnout |
| returned-favor | C 4.3.C.1 social reciprocity norm; W Norm of reciprocity |
| child-in-the-store | C 4.3.C.1 social responsibility norm |
| hissing-heater | C 4.3.C.2; O 12.6 bystander effect, diffusion of responsibility |
| two-kinds-of-meeting | C 4.3.B.2; O 12.4 group polarization and groupthink |
| failed-exam | C 4.4.A.2; O 11.2 the defense mechanisms |
| inkblots | C 4.4.A.3; O 11.9 projective tests; W Projective test: criticized for reliability and validity |
| loved-only-when | C 4.4.B.1; O 16.2 unconditional positive regard |
| sunflower | C 4.4.B.1 the self-actualizing tendency; O 11.5 |
| what-freud-could-not-test | O 2.1 many of Freud's ideas are not falsifiable; C 2.C |
| the-swim-team | C 4.5.A.1; O 11.4 reciprocal determinism |
| tries-new-food | C 4.5.B.2; O 11.7 openness |
| warm-and-trusting | C 4.5.B.2; O 11.7 agreeableness |
| questions-that-go-together | C 4.5.B.2 inventories built with factor analysis |
| same-boss-two-days | C 4.5.B.1 enduring characteristics, typical responses |
| three-choices | C 4.6.A.4 Lewin's three conflicts |
| reading-for-prizes | C 4.6.A.2; O 10.1 the overjustification effect |
| warm-up-music | C 4.6.A.1; O 10.1 the Yerkes-Dodson law |
| spider-builds-a-web | C 4.6.A.3; O 10.1 instincts |
| free-climbing | C 4.6.A.5; W Sensation seeking: the four components |
| full-but-dessert | C 4.6.B.1 hormones and external factors |
| push-or-pull | C 4.6.A.1, 4.6.A.2; O 10.1 drives and homeostasis |
| lonely-exile | C 4.6.B belongingness motivates behavior |
| a-racing-heart | C 4.7.A.1 a cognitive label; O 10.4 arousal and its label |
| smile-study-repeated | C 4.7.A.1 mixed results; W Facial feedback hypothesis: 17 laboratories found no effect in 2016, a meta-analysis a small one |
| open-to-the-new | C 4.7.A.2; W Broaden-and-build |
| grandmothers-funeral | C 4.7.B.2; O 10.4 display rules |
| faces-from-far-away | C 4.7.B.1 mixed results on universal emotions |
| dog-means-danger | C 4.7.B.2 elicitors |
| first-body-or-first-mind | C 4.7.A.1; O 10.4 theories differ on the order |
| scratches-and-auditions | C 5.1.B.1 stress and immune suppression; O 14.3 stress hormones and weakened immune function |
| the-long-siege | C 5.1.C.1; O 14.1 the three stages |
| flat-tire-and-rain | C 5.1.B.2 daily hassles; O 14.2 |
| caught-in-the-headlights | C 5.1.C.1 fight, flight, freeze |
| two-weddings | C 5.1.B.2; O 14.1 appraisal as threat or challenge |
| breathing-or-talking-to-the-boss | C 5.1.D; O 14.4 |
| aces-are-not-destiny | C 5.1.B.2 ACEs as a source of stress |
| three-good-things | C 5.2.A.1, 5.2.B.1; docs/fact-checks/fact-terms.md the three good things diary |
| using-ones-strengths | C 5.2.B.2 the six virtues; W Values in Action Inventory of Strengths: fairness under justice |
| after-the-fire | C 5.2.B.3; W Post-traumatic growth |
| not-just-the-absence | C 5.2.A.1 |
| happy-people-give-thanks | C 5.2.B.1 with skill 2.C directionality |
| three-signs-of-a-disorder | C 5.3.A.1 dysfunction, distress, deviation; O 15.1 |
| one-label-many-doors | C 5.3.A.2 stigma and the consequences of a diagnosis |
| two-handbooks | C 5.3.A.3 DSM and ICD; O 15.2 |
| why-revise | C 5.3.A.3 updated with research; O 15.2 |
| why-is-noah-depressed | C 5.3.B.1 to 5.3.B.8 the perspectives and the eclectic approach |
| two-risks-together | C 5.3.C.1, 5.3.C.2; O 15.3 diathesis-stress |
| fear-that-used-to-help | C 5.3.B.6 |
| diagnosis-by-video | C 5.3.A.3 training and evidence-based tools |
| voices-and-silence | C 5.4.B; O 15.8 positive and negative symptoms, the dopamine hypothesis |
| high-and-less-high | C 5.4.D.1; W Bipolar II disorder: hypomania and major depression; one manic episode means bipolar I |
| two-years-under-a-cloud | C 5.4.C.1; W Dysthymia: at least two years; O 15.7 |
| cannot-sit-still | C 5.4.A.1; O 15.10; W Attention deficit hyperactivity disorder: excessive for the age, in several settings |
| trains-and-eye-contact | C 5.4.A.1; O 15.10; W Autism: social communication, routine, focused interests |
| five-fears | C 5.4.E.1; O 15.4; W Agoraphobia: public transit, crowds, lines, being out alone |
| fear-of-offending | C 5.4.E.1.iv; W Taijin kyofusho: fear of offending others |
| why-culture-matters-in-diagnosis | C 5.4.E.1.iii; W Ataque de nervios: screaming, crying, trembling, Caribbean and Iberian |
| thought-and-act | C 5.4.F.1; O 15.5 |
| rooms-full-of-newspapers | C 5.4.F.1; O 15.5 hoarding disorder; W Hoarding disorder |
| found-in-another-city | C 5.4.G.1; O 15.9 dissociative amnesia and fugue |
| back-from-the-flood | C 5.4.H.1 the symptoms as listed; O 15.6 social support after trauma |
| afraid-of-weight | C 5.4.I.1; W Anorexia: restriction, disturbed body image, fear of gaining weight; O 10.2 |
| secret-cycle | C 5.4.I.1; W Bulimia; O 10.2 |
| why-eating-disorders | C 5.4.I.2 several kinds of cause; C Sample question 19 to 21 on twins and anorexia nervosa |
| clusters | C 5.4.J.1; O 15.11; W Personality disorder: the clusters; W Borderline personality disorder: unstable relationships, fear of abandonment |
| two-that-sound-alike | C 5.4.F.1, 5.4.J.1.iii; W Obsessive–compulsive personality disorder: rules, lists, perfection; in line with the self |
| sad-is-not-depressed | C 5.4.C.1; O 15.7 at least two weeks, nearly all day |
| does-therapy-work | C 5.5.A.1 meta-analyses find psychotherapy effective, the alliance; W Common factors theory |
| whatever-comes-to-mind | C 5.5.D.1; O 16.2 free association |
| three-thoughts | C 5.5.D.2 the cognitive triad and restructuring; W Beck's cognitive triad |
| ladder-of-fear | C 5.5.D.2, 5.5.D.3; O 16.2 systematic desensitization |
| stickers-for-speaking | C 5.5.D.3; W Applied behavior analysis |
| watching-the-pulse | C 5.5.D.3; W Biofeedback: heart rate among others |
| must-and-should | C 5.5.D.4; W Rational emotive behavior therapy: irrational beliefs |
| accept-and-change | C 5.5.D.4; W Dialectical behavior therapy: acceptance and change, borderline personality disorder |
| eight-people-in-a-circle | C 5.5.E; O 16.3 group therapy |
| memories-under-hypnosis | C 5.5.F.1 helps with pain and anxiety, not with memories or age regression; W Hypnosis |
| medicine-cabinet | C 5.5.G.1; O 16.2 the table of drugs, tardive dyskinesia; W Tardive dyskinesia: tongue and lips; S anti-anxiety medications act quickly, and long use may lead to tolerance or dependence; levels of lithium have to be checked |
| magnet-or-current | C 5.5.G.2; O 16.2; W Electroconvulsive therapy: anesthesia, memory loss; S magnetic stimulation needs no anesthesia; electroconvulsive therapy usually takes effect within the first week |
| the-lobotomy | C 5.5.G.2; W Lobotomy: about 40,000 in the United States and 17,000 in England; loss of initiative |
| hospitals-emptied | C 5.5.B.1; O 16.1; S 558,922 patients in state and county mental hospitals in 1955, about 57,000 in 1998; W Deinstitutionalization in the United States |
| ethics-in-the-practice | C 5.5.A.1, 5.5.C.1 nonmaleficence, fidelity, integrity, respect; cultural humility |
| evidence-or-anecdote | C 5.5.A.1 evidence-based interventions; O 2.3 the placebo effect |
