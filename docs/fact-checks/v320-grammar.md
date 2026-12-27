# Usage checks for the grammar families (v3.20.0, 27 December 2026)

What the changed Conventions families treat as an error, and what they stay off because
careful writers disagree. **What the two exams test was read on their own pages** on
27 December 2026 (next section). The points of usage further down rest on a web search of the
same day, read through the search summary and not opened (**search result only**): Merriam-Webster,
Chicago, Purdue and the university writing centers were not among the hosts this session may open.

## What the exams say they test

Read 27 December 2026:

- **AF**: College Board, [Assessment Framework](https://satsuite.collegeboard.org/media/pdf/assessment-framework-for-digital-sat-suite.pdf),
  version 4, September 2026, sections 3.5.4 and Table A34 (p. 182). The same for the SAT and both PSATs (3.4.1).
- **SI**: [Skills Insight](https://satsuite.collegeboard.org/media/pdf/skills-insight-digital-sat-suite.pdf), July 2026, Table 9.
- **PT**: the answer explanations of the official paper practice tests, SAT 4 to 11, PSAT/NMSQT and PSAT 10 1 to 3,
  PSAT 8/9 1 to 3 ([list](https://satsuite.collegeboard.org/practice/practice-tests/paper)). Each names "the convention being
  tested". They were counted by convention; no question was used.
- **ACT-S**: ACT College and Career Readiness Standards,
  [English](https://www.act.org/content/act/en/college-and-career-readiness/standards/english-standards.html).
- **ACT-D**: ACT, descriptions of the [English](https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/description-of-english-test.html)
  and [Math](https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/description-of-math-test.html) tests.
- **R2519**: ACT Research, [Design Framework for the ACT Enhancements](https://www.act.org/content/dam/act/unsecured/documents/R2519-Design-Framework-for-the-ACT-Enhancements-2026-02.pdf), February 2026.

| Point | SAT, PSAT/NMSQT, PSAT 8/9 | ACT | In the app |
|---|---|---|---|
| Paired punctuation around a supplement | Tested: "incorporate supplementary information (e.g., appositives, parentheticals) using appropriate punctuation" (AF). The marks must match: "a dash can't be paired with a comma" (PT). One explanation (SAT 11) does call a comma and a dash a pair | Tested: "use commas to set off simple parenthetical elements", "use punctuation to set off complex parenthetical elements" (ACT-S, PUN 404, 503) | the same: every wrong option has an unmatched or missing mark |
| Whether dashes are better than commas when the supplement has commas of its own | not said | not said | the comma pair is not offered as wrong |
| Items in a series; semicolons in a complex series | tested (AF; PT) | tested (PUN 302, 601) | the same |
| No punctuation between subject and verb, verb and object, preposition and object | tested (AF; SI; PT) | tested (PUN 201, 401, 501) | the same |
| Pronoun and antecedent | "agreement in number between a pronoun and its antecedent" (AF); 10 questions in PT, all on number, some with a wrong option that is "ambiguous" | agreement (USG 303, 502), "vague and ambiguous pronouns" (USG 503), shifts in person (SST 502, 602) | the same |
| Pronoun case, who and whom, reflexives | **on no list, and in no question of PT** (some 250 Conventions questions, a few of them in two tests) | tested: "reflexive pronouns, the possessive pronouns its and your, and the relative pronouns who and whom" (USG 602) | **Changed:** the skill Pronouns stays in the lessons of the three tests but is no longer dealt in their practice tests. On the ACT nothing changes |
| Parallel structure | **on no list, and in no question of PT** | tested (SST 401, 501, 701) | **Changed** in the same way |
| Its, their, there; possessive and plural nouns | tested, "Genitives and Plurals" (AF) | tested (USG 305, PUN 402, 504, 603) | the same |
| Verb tense, finite and nonfinite verbs, placement of modifiers | tested (AF); with subject-verb agreement the largest groups in PT | tested (USG 501, SST 401) | the same |
| Collective nouns (committee, team) | **the pages do not name them**; none in PT | not named | asked only where the sentence settles the number |
| Subject-verb agreement | "agreement in number between a subject and a verb" (AF); hard ones put nouns of another number between (SI) | also inverted order and indefinite pronouns (USG 601) | the same |
| Wordiness, redundancy | on no list | tested: Knowledge of Language (ACT-D; KLA 301 to 701) | Concision: ACT; on the SAT in lessons only |

### The ACT's layout and descriptions, against `content/exams/act/exam.yaml`

| Point | Source | In the app |
|---|---|---|
| English 50 questions, 35 minutes; Math 45, 50 minutes; Reading 36, 40 minutes; Science 40, 40 minutes | [The ACT](https://www.act.org/content/act/en/products-and-services/the-act.html) | right |
| Of these 10, 4, 9 and 6 are field test questions that do not count | [Understanding Your Scores](https://www.act.org/content/act/en/products-and-services/the-act/scores/understanding-your-scores.html) | not said in the app |
| English: Production of Writing 38-43%, Knowledge of Language 18-23%, Conventions 38-43% | ACT-D | right (midpoints) |
| Math: Number & Quantity 10-12, Algebra 17-20, Functions 17-20, Geometry 17-20, Statistics & Probability 12-15 (Preparing for Higher Math, 80%); Integrating Essential Skills 20 | ACT-D | right (midpoints); Essential Skills are not dealt apart |
| Science: Interpretation of Data 38-50, Scientific Investigation 18-32, Evaluating Scientific Arguments and Models with Evidence 24-38 | [Science description](https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/description-of-science-test.html) | right |
| Composite: the average of English, Math and Reading, rounded; Science is optional | Understanding Your Scores; R2519 | right; **changed:** the introduction now says that Science is optional |
| Math questions have four options, not five | R2519 | right |
| Quadratic equations are under Algebra; trigonometric functions under Functions | R2519, Table 1.9 | the app files the skill Quadratics (equations and functions) under Functions and Trig Functions & Triangle Laws under Geometry: each has some of both; left as it is |
| "The ACT doesn't provide a formula sheet" | [ACT Math Formulas](https://www.act.org/content/act/en/products-and-services/the-act/test-preparation/act-math-formulas.html) | see `v320-refsheets.md` |
| Calculators only in Math; none with a computer algebra system; Desmos built in online | [Calculator Policy](https://www.act.org/content/act/en/products-and-services/the-act/test-day/calculator-policy.html) | nothing in the app says otherwise |

## Paired punctuation (`punct_dash_paren`)

- An interruption inside a sentence needs two matching marks: confirmed above for both exams.
- Commas around a list that has commas of its own ("The oldest trees, two oaks, an elm, and a
  beech, predate the village"). A Macmillan handbook, the Canadian government's writing guide
  ("a dash can make a sentence clearer when the apposition contains a comma"), the Naval
  Postgraduate School's writing center and Grammarly all recommend dashes there **for
  clarity**. None of the results calls the commas an error. Chicago's section "Em dashes
  instead of commas, parentheses, or colons" (6.85 in the 17th edition) was not readable.
  So the comma pair is no longer offered as a wrong answer. Every wrong option now has an
  unmatched pair, a missing mark, or a semicolon or colon that breaks the sentence.
- Items in a list that contain commas ("Lyon, France; Turin, Italy") take semicolons: Yale's
  writing center says so. `punct_semicolon_list` is unchanged.

## Agreement and pronouns

| Point | What the search showed | What the app does |
|---|---|---|
| Collective nouns | American usage: singular when the group acts as one, with "its" (American Heritage note, Touro and other writing centers); plural when members act separately | Verb families use committee, jury, board, council, orchestra, choir, company, agency, club. Cast, crew, faculty, family and audience are gone. "Its" for a group of people only where the sentence says it acts as one body; elsewhere organizations and places |
| "Neither of the ...", "either of the ..." | Merriam-Webster: generally singular, but a plural verb is quite common when a prepositional phrase comes between | Not asked |
| "Neither ... nor", "either ... or" | The verb agrees with the nearer subject (CJR citing Merriam-Webster; Dictionary.com; Editor's Manual) | Asked |
| "One of the people who is/are" | Merriam-Webster's usage dictionary accepts both; formal guides prefer the plural | Not asked. "The only one of the ... who" and plain clauses are |
| "A number of", "the number of", "a majority of" + plural | Chicago Q&A: plural, singular, plural | Asked |
| "More than one of the" | No ruling found | Not asked |
| "None of the" | Merriam-Webster has a note that both are used | Not asked |
| Amounts of money, time, distance | Singular as one amount (VOA, Toronto, Lund, Saylor) | Asked, beside counted things that take the plural |
| Singular "they" | Merriam-Webster: long in use; Chicago: generic use long thought informal, now widely accepted | "They" is never offered against a singular person |
| Vague "this", "it", "they" | Purdue OWL: a pronoun must point to one noun; if not, repeat the noun. Writing Commons: add a noun after "this" | Asked with options that differ in grammar (a comma splice, a doubled subject), or with a stem that asks for the clearest wording |

## Other usage

- **"Only" before the verb** ("Maya only answered three"): Merriam-Webster says that in edited
  prose "only" tends to stand right before what it modifies; Dictionary.com says placing it
  before the verb has long been common and is rarely confusing. It was offered as a wrong
  answer in ten sentences. It is not offered any more; the wrong options now change the
  meaning ("only Maya answered three").
- **"Different than"**: Merriam-Webster: both "different from" and "different than" are
  standard. It was a wrong answer in four sentences; removed.
- **"Between" with three or more**: a secondary source says it is used that way;
  Merriam-Webster's entry was not reached. Removed as a wrong answer beside "among".
- **"Anxious" for "eager"**: Merriam-Webster notes that respected writers use it so. Removed.
- **"Agree to" a plan**, **"identical with"**, **"independent from"**: removed as wrong answers
  as a precaution; not looked up.
- **"If I was"** beside a contrary-to-fact "were": removed as a precaution. "Insisted that he
  was on time" is good English in another sense, so the sentence now says "demanded".
- **Futurate present** ("Tomorrow the pilot travels to the site") is normal English for plans, so
  the simple present is no longer a wrong answer to a question set in the future; an
  agreement error or a past form takes its place. Not looked up; removed as a precaution.
  The same goes for "will" in a present habit ("Most afternoons, students will skate").
- **Opening clauses** ("After volunteers had restored it, the old carousel reopened") were
  offered as dangling modifiers. They are good English and were replaced.
- **Comma after an opening dependent clause**: Cottey College and the NPS writing center
  state the rule, after Purdue. `punct_no_comma` now asks it as its contrast case.

## Sources for the points of usage (search results of 27 December 2026, not opened)

- https://fiveable.me/digital-sat/unit-8/boundaries-within-sentences/study-guide/t4DAyfieTftwkhnq
- https://www.albert.io/blog/dashes-and-parenthetical-elements-act-english-review/
- https://nos-langues.canada.ca/en/writing-tips-plus/em-dash
- https://nps.edu/web/gwc/dashes-and-hyphens, https://nps.edu/web/gwc/commas-introductory
- https://digfir-published.macmillanusa.com/writershelp/writershelp_ch7_108.html
- https://www.grammarly.com/blog/punctuation-capitalization/what-is-an-em-dash/
- https://poorvucenter.yale.edu/sites/default/files/2024-12/Common%20Punctuation%20Issues%20in%20Graduate%20Writing.pdf
- https://www.merriam-webster.com/dictionary/neither, .../dictionary/different, .../dictionary/only
- https://www.merriam-webster.com/grammar/notional-agreement-subject-verb-principle-proximity
- https://www.merriam-webster.com/grammar/can-anxious-be-used-to-mean-eager
- https://editorsmanual.com/articles/one-of-singular-plural/
- https://www.chicagomanualofstyle.org/qanda/data/faq/topics/Usage/faq0402.html and the Plurals pages
- https://touro.edu/departments/writing-center/tutorials/verb-agreement-with-collective-singular-nouns
- https://advice.writing.utoronto.ca/english-language/expressions-of-quantity/
- https://owl.purdue.edu/owl/multilingual/multilingual_students/pronouns/pronouns_clarity.html
- https://www.dictionary.com/browse/only

## Still to confirm

- Chicago, "Em dashes instead of commas": does it call dashes required, or only clearer, around an element with
  commas inside? The page could not be opened. Neither exam says it, so the app asks nothing that depends on it.
