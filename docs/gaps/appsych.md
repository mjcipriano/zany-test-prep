# AP Psychology (`appsych`)

**Specification read:**
- AP Psychology Course and Exam Description, https://apcentral.collegeboard.org/media/pdf/ap-psychology-course-and-exam-description.pdf. Cover carries "Effective Fall 2024" and "Effective Fall 2025", V.1, © 2024. Read through a summarizing fetch in chunks, not word for word.
- CED Clarifications and Corrections, https://apcentral.collegeboard.org/media/pdf/ap-psychology-course-and-exam-description-clarifications.pdf, changes implemented October 2025 (wording fixes; no topics added or removed).
- AP Psychology Exam page, https://apcentral.collegeboard.org/courses/ap-psychology/exam (exam on 14 May 2027, digital in Bluebook), and course page, https://apcentral.collegeboard.org/courses/ap-psychology (unit and practice weights).
- AP Psychology Exam Revisions, https://apcentral.collegeboard.org/courses/ap-psychology/revisions-2024-25/exam (100 five-option questions became 75 four-option questions).
- Would not open: a direct download of the PDF (host blocked), so no full-text search of the CED. No DSM edition is named in the text I was shown; "DSM-5-TR" is unconfirmed.

## Verdict
The app follows the current five-unit framework and the right Section I shape (75 questions, 90 minutes, four options), and nothing I read is a leftover from the old nine-unit course. But the whole exam is built from 148 terms, each with one definition and two one-sentence situations, which is roughly a quarter of the vocabulary the CED names, and six official topics have no term at all. The 35% of the real multiple-choice section that tests research design and data (described studies, tables, graphs, statistics) is practiced only as "name this term", with no data anywhere.

## Coverage against the official outline
| Official unit | Official weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Biological Bases of Behavior | 15–25% | `psy_research`, `psy_neurons`, `psy_brain` | 23.1% (216) | Thin: 1.1 missing; 1.5 and 1.6 two terms each; a third of the unit is research terms, which the CED treats as a practice |
| 2 Cognition | 15–25% | `psy_perception`, `psy_memory`, `psy_intelligence` | 23.1% (216) | Thin: 2.5 missing; 2.1, 2.3, 2.6 sparse |
| 3 Development and Learning | 15–25% | `psy_development`, `psy_learning` | 15.4% (144) | Thin: 3.1, 3.3, 3.5 missing; 3.2 one term |
| 4 Social Psychology and Personality | 15–25% | `psy_social`, `psy_personality` | 15.4% (144) | Thin: 4.1, 4.2, 4.6, 4.7 two or three terms each |
| 5 Mental and Physical Health | 15–25% | `psy_health`, `psy_disorders`, `psy_treatment` | 23.1% (216) | Thin: 5.3 missing; 5.4 has 10 of about 30 named disorders |
| Practice 2 Research Methods and Design | 25% of MCQ | `psy_research` (12 terms) | 7.7% (72) | Thin, and recall only |
| Practice 3 Data Interpretation | 10% of MCQ | none | 0% | Missing |

Unit shares all sit inside the official ranges (verified by count).

## Gaps

### G1. No research-design or data questions in exam form
- Severity: High
- Kind: skills / stimulus
- Official: Section I is 65% Practice 1, 25% Practice 2, 10% Practice 3; it mixes discrete questions with sets on a shared research scenario, table or graph (CED exam overview). Of the CED's 21 sample questions, 12 are keyed to Practices 2 or 3; about 8 use a table or graph (the fetch tool's count, not mine).
- App: 0 figures, 0 tables, 0 passages in 936 questions. `psy_research` asks only which term a one-sentence situation shows. No question gives a study and asks for its flaw, whether a causal claim is allowed, or whether ethics were followed.
- Suggested work: a study-scenario family (short study, 2 or 3 questions each on design, variables, confounds, generalizability, ethics, conclusions) across all five units, plus sets with tables and simple bar or scatter figures.
- Size: L

### G2. Statistics vocabulary and calculation absent
- Severity: High
- Kind: missing topic
- Official: skills 3.B and 3.C: mean, median, mode, range, standard deviation, percentile rank, normal curve, skew, bimodal distribution, regression toward the mean, correlation coefficient and scatterplots, effect size, statistical significance.
- App: none of median, standard deviation, percentile, skew, effect size, statistical significance, correlation coefficient or scatterplot appears anywhere (searched).
- Suggested work: a `psy_data` skill with computed items and interpretation of r, p and effect size.
- Size: M

### G3. Six official topics have no questions
- Severity: High
- Kind: missing topic
- Official: 1.1 Heredity and Environment (twin and adoption studies, natural selection, eugenics); 2.5 Storing Memories (rehearsal types, amnesias, Alzheimer's disease); 3.1 Themes and Methods (cross-sectional, longitudinal); 3.3 Gender and Sexual Orientation; 3.5 Language (phonemes, morphemes, babbling, telegraphic speech, overgeneralization); 5.3 Explaining and Classifying Disorders (DSM and ICD, stigma, perspectives, biopsychosocial and diathesis-stress models).
- App: no term from any of them (searched).
- Suggested work: add term tables for each; write 3.3 and 5.3 by hand with care.
- Size: M

### G4. Sensation, sleep and perception nearly empty
- Severity: High
- Kind: thin topic
- Official: 1.6 names about 45 terms (thresholds, Weber's law, color theories, pitch theories, deafness types, taste, gate control, vestibular sense); 1.5 about 18 (NREM stages, dream theories, sleep disorders); 2.1 Gestalt principles, depth cues, constancies, change blindness.
- App: `psy_brain` has transduction, sensory adaptation, REM sleep, circadian rhythm; `psy_perception` has four perception terms and no Gestalt or depth cue.
- Suggested work: split into separate sensation, sleep and perception skills of 12 or more terms each.
- Size: M

### G5. Vocabulary breadth across the other topics
- Severity: High
- Kind: thin topic
- Official: the CED's Essential Knowledge lists the exact terms that may be tested.
- App: 148 taught terms. A string search for about 680 CED terms found 202 anywhere in the content, an upper bound. Examples absent: drug classes, split-brain, plasticity; multi-store model, context-dependent memory, testing effect; Piaget's stage names, zone of proximal development, identity statuses, seven of the eight psychosocial stages; spontaneous recovery, taste aversion, shaping, fixed-ratio; actor-observer bias, deindividuation, altruism; denial, repression, reciprocal determinism; arousal theory, Yerkes-Dodson; ADHD, autism spectrum disorder, eating disorders, personality-disorder clusters; exposure therapy, DBT, ECT, lithium, hypnosis, deinstitutionalization.
- Suggested work: extend each table to the CED term list, about 400 more terms.
- Size: L

### G6. Application is one sentence deep and tiers barely differ
- Severity: Medium
- Kind: level
- Official: skills 1.A and 1.B apply concepts and cultural or cognitive-bias reasoning to new scenarios.
- App: six templates. Easy is definition matching plus situation-to-term; medium and hard reuse the same 296 situations in other directions (hard is 117 two-situation pairings, 107 situation-to-definition, 88 term-to-situation). Options often come from other categories, for example `appsych-psy-psy-research-medium-q10` (one variable among three methods). A student sees every situation after a few sessions.
- Suggested work: more situations per term, distractors from the same sub-family, multi-concept vignettes, questions on causes and predictions.
- Size: L

### G7. Free response not offered
- Severity: Medium
- Kind: format
- Official: Section II is 33.3% of the score: Article Analysis Question and Evidence-Based Question, 70 minutes.
- App: none, and it says so.
- Suggested work: multiple-choice sets on a summarized study that mirror the AAQ parts and the EBQ's claim-and-evidence step; shares work with G1.
- Size: M

### G8. Lessons are term lists, the same at all three tiers
- Severity: Medium
- Kind: other
- App: easy, medium and hard lessons for a skill are identical (checked `psy_disorders`, `psy_research`, `psy_treatment`), and show 8 of the 12 terms. Explanations restate the definition and never say why a wrong option is wrong.
- Suggested work: one fuller lesson per skill covering every term and the usual confusions.
- Size: M

### G9. Wording differs from the CED in places
- Severity: Low
- Kind: out of date
- Official: Big Five "emotional stability"; "facial-feedback hypothesis"; "aversion therapies"; Bipolar I and II; OCD and PTSD in their own categories.
- App: neuroticism only (`appsych-psy-psy-personality-easy-q08`); "facial feedback effect"; "aversive conditioning"; a single "bipolar disorder" that must alternate with depression; the generator groups OCD under anxiety.
- Suggested work: use CED terms, keeping the textbook synonym in the explanation.
- Size: S

## Outside the specification, wrong or unsuitable
- No wrong key found in what was read. Nothing unsuitable for teenagers; disorder wording is respectful. Suicide, eating disorders, gender, sexuality and group differences in intelligence do not appear at all (G3, G5).
- `appsych-psy-psy-personality-medium-b0007`, `-b0012`: the pen-in-teeth finding is stated as fact; its replication record is mixed (my judgement, not checked against the CED).
- `appsych-psy-psy-disorders-hard-q12`, `-medium-q07`: "several personalities with different names" is the popular picture of dissociative identity disorder.
- `appsych-psy-psy-learning-medium-b0002`: fortnightly pay "regardless of how much is produced" is not contingent on a response; arguable as fixed-interval.
- `appsych-psy-psy-treatment-easy-b0009`: two wrong options say the same thing. A similarity check flags 25 such questions; only this one was reviewed.
- `exam.yaml` description: "organised" (British spelling).
- Only Erikson is named, correctly. Classic studies appear unnamed and without critique.

## Sample read
Beyond the pack: 44 questions across all 13 skills and three tiers, six lessons, and the full term table in `psych_gen.py`. Definitions are accurate; situations are clear and original; answer positions are balanced. Weaknesses are those in G6 and G8.

## Not checked
The full CED text; whether DSM-5-TR is named; released free-response questions; how the timed test draws its 75 questions; most of the 936 questions.
