# AP Physics 1: Algebra-Based (`apphysics1`)

**Specification read:**
- *AP Physics 1: Algebra-Based Course and Exam Description*, Effective Fall 2024, V.1: https://apcentral.collegeboard.org/media/pdf/ap-physics-1-course-and-exam-description.pdf
- *CED Clarifications and Corrections* (changes for Fall 2026, first examined May 2027): https://apcentral.collegeboard.org/media/pdf/ap-physics-1-course-and-exam-description-clarifications.pdf
- *AP Physics 1 Exam* page (exam Wed 5 May 2027): https://apcentral.collegeboard.org/courses/ap-physics-1/exam
- Course page (units, practices): https://apcentral.collegeboard.org/courses/ap-physics-1

Everything opened. The PDF was read in four parts through a summarizing fetch: the free-response practice-weight table came out garbled, and the CED never states "four options, no multi-select" in words (all 15 sample items are single-answer A–D), so that point is unconfirmed.

## Verdict
The frame is right for May 2027: eight units, 42 questions in 85 minutes, four options, g = 10 m/s² (the CED uses g ≈ 10 N/kg), no leftover waves, circuits or electrostatics, and every answer I worked was correct. The content is the wrong kind of practice, though: about 87% of questions substitute numbers into a formula, where the exam gives that skill 20–25% of the multiple choice. Unit 3 is under-weighted and several official topics have no questions.

## Coverage against the official outline
| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Kinematics | 10–15% | motion_1d, motion_2d | 11.8% | good; 1.4 frames thin |
| 2 Force & Translational Dynamics | 18–23% | newtons_laws, friction_inclines, circular_gravity | 17.6% | slightly low; topics missing (G5) |
| 3 Work, Energy & Power | 18–23% | work_power, energy_conservation | 11.8% | under-weighted |
| 4 Linear Momentum | 10–15% | impulse_momentum, collisions | 11.8% | good; 2D collisions missing |
| 5 Torque & Rotational Dynamics | 10–15% | torque_equilibrium, rotational_dynamics | 11.8% | good; parallel-axis missing |
| 6 Energy & Momentum of Rotating Systems | 5–8% | rotational_energy, angular_momentum_orbits | 11.8% | over-weighted; 6.6 thin |
| 7 Oscillations | 5–8% | shm_period, shm_energy | 11.8% | over-weighted; coverage good |
| 8 Fluids | 10–15% | pressure_buoyancy, fluid_flow | 11.8% | good |

## Gaps
### G1. Calculation dominates; the exam's reasoning skills are barely practiced
- Severity: High
- Kind: skills
- Official: multiple-choice weights by skill (CED pp. 172–173): 2.A derive symbolic expression 15–20%, 2.B calculate 20–25%, 2.C compare 10–15%, 2.D functional dependence 10–15%, 3.B make a claim 20–25%, 3.C justify 5–10%. Only 2 of the CED's 15 sample items are numeric.
- App: by my keyword classification of all 1,428: numeric calculation 1,245 (87%); claims about 95; functional dependence about 34; justification about 27; comparison about 20; ranking 1 (`rotational-energy-hard-q08`); symbolic derivation none (no prompt says "in terms of"). The conceptual pools are good but small: about 70 distinct questions.
- Suggested work: per topic, families for symbolic answers, ratio and "doubles" reasoning, ranking, and claim-plus-reason options; cut calculation to about a quarter.
- Size: L

### G2. No free response
- Severity: High (known)
- Kind: format
- Official: Section II is 50% of the score: four questions in 95 minutes (mathematical routines 10 points, translation between representations 12, experimental design 10, qualitative/quantitative translation 8).
- App: none; the 1–5 estimate rests on multiple choice alone.
- Suggested work: stepped multiple-choice versions of the four types (next line of a derivation, the right sketch, the right procedure) with a self-scored rubric.
- Size: L

### G3. No graphs or diagrams as answer options; no question sets
- Severity: Medium
- Kind: stimulus
- Official: sample items 2 and 5 offer four force diagrams and four acceleration graphs; items 4–5 share a stimulus; the exam page describes sets.
- App: 378 figures, always one figure with written or numeric options; most are read for a value (slope, area). No sets.
- Suggested work: four-figure option layout; two-question sets on one figure.
- Size: M

### G4. Unit weights and the timed test
- Severity: Medium
- Kind: weighting
- Official: Unit 3 18–23%; Units 6 and 7 5–8% each.
- App: every skill has 84 questions and the test draws 42 at random with no unit quota (`lib/domain/services/timed_test.dart`), so each of those units expects about 5 questions, against 8–10 and 2–3.
- Suggested work: unit quotas on the module (the `quotas` mechanism exists); a third Unit 3 skill.
- Size: S

### G5. Unit 2 topics with no or almost no questions
- Severity: Medium
- Kind: missing topic
- Official: 2.9 banked curves, conical pendulum, tangential and net acceleration; 2.6 apparent weight, weightlessness, inertial versus gravitational mass; 2.7 static friction up to μₛN.
- App: banked, conical, tangential acceleration: 0. Apparent weight: 1 (`newtons-laws-medium-q07`). Static friction: one flat-curve template and two concept items.
- Suggested work: families for each.
- Size: M

### G6. Gravitational energy and orbits
- Severity: Medium
- Kind: missing topic
- Official: 3.3 U = −Gm₁m₂/r; 6.6 energy and angular momentum in circular and elliptical orbits, escape velocity; 2.9 Kepler's third law.
- App: U = −GMm/r, orbital energy, escape: 0. `orbits` subskill is 9 questions from three templates.
- Suggested work: an orbits family set, mostly qualitative.
- Size: M

### G7. Hard tier is not hard
- Severity: Medium
- Kind: level
- Official: harder items combine ideas or need multi-step reasoning without numbers.
- App: many hard items are one substitution (`rotational-energy-hard-b0015` P = τω; `rotational-energy-hard-q10` W = τθ; `shm-period-hard-b0004`). Estimated time is about 82 s in every tier.
- Suggested work: make hard the home of G1's reasoning forms and two-principle problems.
- Size: M

### G8. Other missing subtopics
- Severity: Medium
- Kind: missing topic
- Official: 4.3 two-dimensional collisions (semiquantitative); 4.2 slope of momentum–time graph; 5.4 parallel-axis theorem; 6.2 torque–angle graph; 6.3 angular momentum of a point object; 6.5 rolling while slipping (qualitative); 8.4 Bernoulli with a height change.
- App: 0 questions for each (searched). Elastic collisions with numbers: 3.
- Suggested work: one family each.
- Size: M

### G9. Kinematics: frames and representations
- Severity: Low
- Kind: thin topic
- Official: 1.4 limits relative velocity to one dimension; 1.3 motion diagrams and linked graphs.
- App: 12 boat and plane questions are two-dimensional (outside the boundary, harmless); none in one dimension; no motion diagrams; `motion_2d` has no figures.
- Suggested work: 1D frame family; trajectory and motion-diagram figures.
- Size: S

### G10. Answer cues
- Severity: Low
- Kind: other
- Official: none; project rule 3.
- App: in 1,224 numeric questions the answer is one of the two middle values 73% of the time (chance 50%) and the largest 11%. "It depends…" appears in 17 questions and is never right; `impulse-momentum-easy-q11` has "It cannot be determined". An "equal / same / zero" option is right in 49 of the 88 questions offering one. The roadmap's round-number cue is nearly gone (9 cases).
- Suggested work: rebalance rank; make "it depends" right sometimes.
- Size: S

### G11. Explanations and lessons are thin
- Severity: Low
- Kind: other
- App: explanations are one line; 893 of 4,284 wrong-answer notes are generic ("Recheck each factor in the calculation." 319 times). The 51 lessons hold 17 distinct texts, repeated across tiers, as formula cards.
- Suggested work: a specific slip per distractor; tier-specific lessons that teach reasoning.
- Size: M

## Outside the specification, wrong or unsuitable
- No wrong key found.
- British usage: "labelled" in 63 questions and 25 alt texts; "lift" for a hoist in 8; "Turn Ff round" (`newtons-laws-hard-q08`).
- Unrealistic values: tables 20–80 m high in 18 projectile questions (`motion-2d-easy-b0006`); a cyclist at 5–6 m/s² for 5–6 s (`motion-1d-easy-b0013`); "a train moving at 0 m/s" (`motion-1d-easy-b0003`).
- Odd precision and filler: 16.875 kPa (`fluid-flow-hard-q04`); 7,002 N distractor (`circular-gravity-hard-q12`).

## Sample read
Beyond the pack: about 290 questions (one per family and tier for all 66 families, 24 random with rationales, all nine concept pools, the qualitative figure items) and 12 lessons. I worked the numeric ones I read; all keys held, and a script found the 11 bounce-collision diagrams conserve momentum without gaining kinetic energy. No duplicates. Distractors are mostly real slips. The best-fit-line questions (46) and linearization choices (6) are a strength.

## Not checked
Rendered figures (alt text only); about 1,100 questions individually; the scoring model; the generators were not run. The skill-mix figures in G1 come from keyword rules, not hand-labelling.
