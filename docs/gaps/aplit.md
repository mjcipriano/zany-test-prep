# AP English Literature and Composition (`aplit`)

**Specification read:**
- *AP English Literature and Composition Course and Exam Description*, effective Fall 2024, V.1: https://apcentral.collegeboard.org/media/pdf/ap-english-literature-and-composition-course-and-exam-description.pdf (read in three parts; pp. 133-150 for the exam).
- AP Central exam page, for the exam of 5 May 2027: https://apcentral.collegeboard.org/courses/ap-english-literature-and-composition/exam
- AP Students assessment page (same exam): https://apstudents.collegeboard.org/courses/ap-english-literature-and-composition/assessment
- All opened. The description gives no length for multiple-choice passages; I infer one from its sample prose passage (about 600 words).

## Verdict
The 504 reading questions are well made: in about 240 read I would overturn no key, and nearly all ask what a detail does, not what it is called. The content is not complete. Nothing was published after 1930, while the description says the exam uses more twentieth-century and contemporary texts than earlier ones; 55% of the score (three essays) is untrained; and 288 questions (36% of the bank) drill terms out of context, a form the exam does not use. The timed test matches Section I in count, time and set structure.

## Coverage against the official outline
Shares are of the 504 reading questions; the skill rows are my estimate from the sets I read, not a full count.

| Official unit or skill | Official weight (MC) | App skills | App share | Judgement |
|---|---|---|---|---|
| Short fiction (Units 1, 4, 7) plus longer fiction or drama (Units 3, 6, 9) | 42-49% + 15-18% | `lit_prose_character`, `lit_prose_narration`, `lit_prose_language` (17 fiction excerpts, 4 drama) | 50% (drama 9.5%) | slightly thin |
| Poetry (Units 2, 5, 8) | 36-45% | `lit_poem_meaning`, `lit_poem_language`, `lit_poem_structure` | 50% | over-weighted |
| 1 Character | 16-20% | `lit_prose_character` | 17% | good |
| 2 Setting | 3-6% | part of `lit_prose_narration` | about 4% | good |
| 3 Plot and structure | 16-20% | `lit_poem_structure`, part of `lit_prose_narration` | about 20% | good |
| 4 Narrator or speaker | 21-26% | `lit_prose_narration`, `lit_poem_meaning` | about 25% | good |
| 5 Word choice, imagery, symbols; 6 Comparison | 10-13% each | `lit_poem_language`, `lit_prose_language` | 33% together | over-weighted |
| 7 Literary argumentation | 10-13% | none of its own | under 3% | thin |
| (not in the exam) terms without a passage | 0% | `lit_poetics`, `lit_figures`, `lit_narrative`, `lit_drama` | 288 more questions | over-weighted |

## Gaps

### G1. No text after 1930
- Severity: High
- Kind: stimulus
- Official: the exam has more twentieth-century and contemporary texts than pre-twentieth-century ones (CED p. 134). The CED multiple-choice samples are from 1853 and 1973.
- App: 42 texts; 22 are pre-1900 and 20 date from 1900-1930. There is no free verse after Eliot and no contemporary prose.
- Suggested work: write original passages and poems in contemporary idiom (clearly labelled as written for the app), or license a few. Add 1931 works when they enter the public domain on 1 January 2027.
- Size: L

### G2. Free response untrained
- Severity: High
- Kind: format
- Official: three essays (poetry analysis, prose fiction analysis, literary argument on a whole work), 2 hours, 55% of the score, analytic rubrics.
- App: none. The "Estimated AP score" rests on 45% of the exam. No whole-work study supports Question 3.
- Suggested work: multiple-choice items on choosing a defensible thesis, the best evidence for a claim and the stronger commentary; ranked sample paragraphs against the rubric rows. Say on the score screen what it leaves out.
- Size: L

### G3. A third of the bank drills terms without a text
- Severity: Medium
- Kind: skills
- Official: every question follows a passage; no CED sample asks only for a term's name.
- App: 288 questions on 48 terms, two scenarios each (264 distinct prompts). "Hard" is the same recall reworded (for example `aplit-lit-lit-figures-hard-b0006`). They are kept out of the timed test, which is right.
- Suggested work: label them as vocabulary warm-up and stop counting them toward exam readiness; put new effort into passage sets.
- Size: S

### G4. Literary argumentation (skill category 7) is thin
- Severity: Medium
- Kind: thin topic
- Official: 10-13% of the multiple choice.
- App: a keyword search found four whole-text interpretation items (for example `aplit-lit-lit-poem-meaning-easy-q04`) and none asking which evidence supports a claim.
- Suggested work: add one or two per set: best interpretation of the whole, best evidence for a stated reading.
- Size: M

### G5. Narrow range of periods and authors
- Severity: Medium
- Kind: stimulus
- Official: a variety of texts by diverse authors across periods.
- App: nothing between 1633 and 1813 and nothing before 1609. Seven of 42 texts are by authors of color (Dunbar, Du Bois, Sui Sin Far, Hughes, McKay, Cullen, Larsen), 14 by women, one in translation; no Native American, Latino or South Asian writer.
- Suggested work, all public domain: Zitkala-Ša, Toomer, early Hurston, Chesnutt, Yezierska, María Cristina Mena, Tagore, Georgia Douglas Johnson, Wheatley, Bradstreet, Swift, Blake, Stevens, Williams, Marianne Moore.
- Size: M

### G6. Wrong answers are often easy to eliminate
- Severity: Medium
- Kind: level
- Official: passages "of varying difficulty"; the harder real items turn on two readings that are each partly true (my judgement).
- App: hard sets (Woolf, Faulkner, Hopkins, Eliot) do demand inference, but many distractors contradict the plain sense, as in `aplit-lit-lit-prose-narration-hard-b0008` choices B and C. Tier is fixed per text, so "hard" mostly means a harder text.
- Suggested work: rewrite one distractor per hard item as a partly true misreading.
- Size: M

### G7. No line numbers; short early passages
- Severity: Medium
- Kind: format
- Official: passages carry line numbers and most sample stems cite them.
- App: stems quote the phrase; ten cite lines (for example `aplit-lit-lit-poem-meaning-hard-b0005`), but the passage panel numbers paragraphs only. Prose runs 290-778 words (median 523; the first nine texts 290-514) against about 600 in the CED sample.
- Suggested work: number poem lines and prose every fifth line; add line-reference stems; lengthen the short excerpts.
- Size: M

### G8. Timed-test mix
- Severity: Low
- Kind: weighting
- Official: poetry is 36-45% of the questions; sets run 8-13.
- App: five sets of eleven; the untagged fifth set can be a poem, giving 60% poetry. Sets are drawn without regard to tier, so a test can be all easy or all hard (read from `timed_test.dart`, not run).
- Suggested work: make the fifth set prose; deal one easy, two or three medium, one or two hard; vary set sizes.
- Size: S

### G9. Thin teaching
- Severity: Low
- Kind: other
- App: 30 lessons share 10 teaching cards (one per skill, identical across tiers). Each wrong choice carries the same generic rationale for its skill.
- Suggested work: tier-specific cards; a specific rationale per distractor.
- Size: M

## Outside the specification, wrong or unsuitable
- No wrong key found. Items that test only a device's name: `aplit-lit-lit-poem-language-hard-q05`, `-easy-q02`, `-easy-q07`, `-medium-q07`; `aplit-lit-lit-poem-structure-medium-q09`, `-medium-b0011`, `-easy-b0009`, `-easy-q09`; `aplit-lit-lit-prose-language-easy-q09`, `-medium-q07` (10 of 504).
- `aplit-lit-lit-poem-meaning-hard-b0010` calls the "You" of Preludes III "the woman", which the poem only implies.
- British spelling in app-written text: `aplit-lit-lit-poem-language-hard-q12` ("travelling"), `aplit-lit-lit-prose-narration-medium-q04` ("neighbourhood"), `exam.yaml` ("organised").
- CED terms absent from the content: stream of consciousness, in medias res, juxtaposition, antithesis, motif, archetype, ambiguity, narrative distance.
- Nothing unsuitable for a teenager found.

## Sample read
Beyond the 48 in the pack: 192 reading questions with passages (16 complete sets: Woolf, Faulkner, Larsen, Middlemarch, Macbeth, Hemingway, Gilman, Gatsby, Sui Sin Far, Donne, Hopkins, Eliot, Dickinson, Frost, Dunbar, Wordsworth), 22 term questions and 8 lessons. Keys held; explanations are short and quote the text. The key is the longest choice in 22% of questions and positions are balanced, so there is no give-away pattern.

Quotations checked: Larsen against Standard Ebooks, Sui Sin Far against a Pressbooks anthology, Hopkins against Poetry Foundation and RPO (published 1918), Cullen against Lehigh's anthology citing *Color* (1925). All matched.

## Not checked
- 312 reading questions and the passages of 26 sets were not read.
- Sui Sin Far's 1909 date was not confirmed. A poets.org printing of Cullen was reported with two variant words; I did not resolve it.
- The app was not run: line numbering and set dealing are read from code.
- Skill-category shares are estimates.
