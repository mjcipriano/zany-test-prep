# Authoring & expanding content

Content is **original, SAT- and ACT-style** material with no copyrighted College
Board or ACT, Inc. items. The canonical source lives in `content/exams/<exam>/`
(`sat`, `act`); the app loads one bundle per exam. See [content.md](content.md)
for the full schema.

Graphs and diagrams are built with `tools/content_gen/figures.py`; the schema is in
[content.md](content.md) under "Figures" and the rules are in
[question-rules.md](question-rules.md), section 11.

## The pipeline

```
content/exams/<exam>/  ──generate──▶  (lessons + questions JSON + manifest.json)
        │                                      │
        │                                      ├─ validate ─▶  python tools/validate_content.py
        └────────────────── build ────────────┴─ bundle ───▶  assets/content/<exam>.bundle.json
                                                              assets/content/<exam>.bank.json
                                                              assets/content/exams.json
```

```bash
python tools/generate_content.py              # (re)generate every exam (sat + act)
python tools/generate_content.py --exam act   # one exam
python tools/dev/run_tests.py                 # tooling + generator unit tests, one process per core
python tools/validate_content.py              # schema + referential + duplicate + variety checks
python tools/build_bundle.py --bump           # write the bundles + exams.json, bumping content_version
python tools/audit/automated_checks.py --strict   # answer keys and explanations worked out again
```

**Content versions.** Each exam's `content_version` (exam.yaml) must change
whenever its content does. `build_bundle.py` fingerprints every exam's content and
records `{content_version, fingerprint}` in `content/exams/<exam>/content.lock.json`.
If the content changed but the version didn't, it stops with an error. Pass `--bump`
(`--bump-part major|minor|patch`, default minor) and it bumps exam.yaml for you.
CI runs it without `--bump`, so a forgotten bump fails CI. The version and a short
fingerprint show in the app under **Settings → Content version** and on **About**.
Commit the lock files with the content.

CI runs the tooling tests, the validator and the answer-key audit for every exam, and
fails if a committed bundle is stale (see `.github/workflows/ci.yml`). Always run **validate →
build_bundle** before committing content changes, and re-run `flutter test` (it
parses the real bundles).

## How content is generated

`tools/generate_content.py` walks a **plan** per exam (`tools/content_gen/exam_plans.py`)
and builds the bank deterministically (fixed seed per exam) so it is reproducible and
auditable.

### Question families (why lessons don't feel templated)

Every generated skill is made of several **item families** — distinct question
*forms* for the same skill, not the same template with new numbers. For example
`linear_equations` mixes "solve for x", "variables on both sides", "which equation
models the situation", "interpret the slope in context", "find the intercept",
"slope through two points", a grid-in, and more. Generator modules expose

```python
FAMILIES = {"linear_equations": {"easy": [fn, fn, ...], "medium": [...], "hard": [...]}}
```

where each `fn(rng, difficulty)` returns a question body (`tools/content_gen/registry.py`
documents the contract). The lesson builder **round-robins across a skill's families**,
so a 20-question lesson cycles through every form; the practice bank draws families at
random. Each emitted item is tagged `family:<name>`, and the validator fails any lesson
built from families that uses fewer than 3 of them or lets one family exceed 50% of
the items (`low_variety_lessons` in its report).

Generator modules:

- **Math** (`math_gen.py`, `math_extra.py`, ACT-only skills in `math_act.py`): every
  answer is *computed*, so correctness is machine-checkable; distractors model common
  errors and each carries a rationale. Items honour `util.OPTION_COUNT` (4 choices for
  the SAT, 5 for ACT Math).
- **Writing / English conventions** (`rw_gen.py`, `rw_extra.py`, ACT usage in
  `rw_act.py`): rule-based/combinatorial items with exactly one defensible answer, in
  several sentence frames and formats per skill. Blank-filling families use a single
  `___` plus an instruction paragraph; the ACT plan rewrites those into the ACT's
  bracketed-portion / **NO CHANGE** format (`exam_plans.act_no_change`).
- **Reading** (`passages.py`, `passages_extra.py`): original authored passages with
  main-idea, inference, structure/purpose, words-in-context and evidence questions,
  plus paired passages for cross-text items. Shared by both exams.
- **Science** (`science_gen.py`, ACT only): data-representation, trends/extrapolation
  and experimental-design items computed from a library of 40 templated experiments
  (tables with real numbers), plus 21 authored conflicting-viewpoint sets (some with
  three scientists).
- **Teaching** (`teaching.py` + `teaching_*_act.py`, `teaching_science.py`): the
  multi-screen mini-lesson shown before each lesson's questions.

To grow the content, add a family to a skill (a new function in its `FAMILIES` list),
or add a `SkillSpec` to the exam's plan (each skill is an independent easy→medium→hard
track), then regenerate. New families need a unit test in `tools/tests/` — the harness
(`tools/tests/helpers.py`) validates every family against the schema on every tier.

### Typed questions (the SAT suite)

`typed_gen.py` holds the families whose answer is typed. `typed_from(fn)` turns a computed
multiple-choice family into one: it keeps the numbers, the key and the explanation, rewords
the stem, and keeps the family's own wrong answers as `mistakes`. A reviewer reads the result:
a stem that needs its options is not converted. The `ty_...` functions there are new families.
All are marked `sat_only`, which the ACT plan leaves out, and a converted family's `base` is
the family it comes from.

`ExamPlan.typed_slots` says which places of every eight hold a typed question, in lessons and
in the bank, so the share is a quarter however many families a skill has. In a practice test,
`typed` on a module in `exam.yaml` gives the number for each domain.

### Checking quality

The full list of rules and the checklist to run is in [question-rules.md](question-rules.md).

`python tools/audit/automated_checks.py --strict` reads the built bundles of every enabled
exam and works out again what can be worked out: the key from the stem, each equality an
explanation or a rationale states, and each equation it solves (`tools/audit/claims.py` lists
the notation it reads). The teaching screens and the free-response tasks are read the same way
(`tools/audit/prose.py`). It is a CI gate. An alarm is an error in the question until shown
otherwise; if the text is right and the notation is new, teach the reader that notation and
add the form, with a wrong figure in it, to `tools/tests/test_audit_claims.py`. The table it
prints counts the equality signs and the claims it could check: a fall means it has gone blind.

`python tools/audit/quality_report.py` reads the built bundles and prints, per exam, the
share of right answers in each position, how often the right answer is the longest or
shortest choice, and how much of each tier uses question forms the other tiers do not.
`--detail` breaks this down by skill; `--tells` lists skills where length, numeric rank
(right answer smallest/largest) or a catch-all choice would help a guesser.
`tools/tests/test_quality.py` holds the thresholds. Rules that follow from it:

- A family listed at more than one tier must change with `difficulty`, or be listed once.
- In a concept table, list every pair of concepts that one situation could illustrate in
  the module's `OVERLAPS`; they will never be offered against each other.
- Do not add an always-wrong catch-all choice ("Cannot be determined"), and do not let
  the right answer be the one tidy, short choice among long ones.

### Practice bank

Beyond the curated lessons, the generator also emits a large **practice bank**
(`content/exams/<exam>/questions/bank/`) that is not bound into any lesson. The
practice modes and the timed test draw from it for near-endless variety. Bank size
per skill tier is controlled by each plan's `bank_per_kind` (per domain) or a
`SkillSpec.bank_per_tier` override and is best-effort: computed math and combinatorial
conventions produce thousands of unique items, while small-space skills
(circles/trig/right-triangles, conflicting viewpoints) and authored reading/pools are
not banked (`no_bank_skills`).

### The SAT suite: no question on two tests

The SAT, the PSAT/NMSQT and the PSAT 8/9 share their families and one stock of hand-written
texts, and `tools/content_gen/suite_split.py` shares both out:

- A **generated question** belongs to one test by a checksum of its prompt and data (four
  sixths SAT, one sixth each PSAT). Each test is built without looking at the others, so
  `--exam psat` alone is always right and a change to one test changes no question of another.
  A PSAT therefore needs about six times as many draws for a question, and a family with few
  possible questions gives it very few: look at the bank sizes after changing one.
- A **hand-written text** belongs to one test with all its questions, by the table in that
  module. What the table does not name is the SAT's. New short texts for a PSAT go into
  `short_texts4_psat.py` or `short_texts4_psat89.py`, and appear on that test only.
- The two PSATs draw all their reading questions, in lessons and bank, from their own texts
  (`SkillSpec` kind `authored`).

What a PSAT leaves out is in its plan (`exam_plans.py`): skills not listed, `out_of_scope`
(families by name and tier), `left_out` (words no math prompt or hard-tier screen may use) and
`refile` (where the multi-step questions of a missing skill go). `teaching_psat.py` replaces
the lesson cards that taught something left out. A new math family for the SAT that goes
beyond a PSAT's scope has to be added to `out_of_scope`. `tools/validate_content.py` compares
the three tests, and `tools/tests/test_suite_split.py` checks the split, the scope, the shares of the math
domains and how many practice tests each reading skill can deal without a repeat.

Math types that only the suite has (graphs to read, regions, models for a scatterplot) are in
`suite_math.py`; its lesson cards are in `teaching_suite.py`, where a screen names the tests it is
left out of. `content/coverage/sat-math.json`, `psat-math.json` and `psat89-math.json` list the
testing points of Appendix B of the assessment framework with the types that test them.

### Questions on data (AP courses)

`tools/content_gen/ap_data.py` holds the shared parts and `ap_data_bio.py`,
`ap_data_chem.py`, `ap_data_psych.py` and `ap_data_social.py` the families. Each draws a
table or figure, works the answer out from the numbers drawn, and asks a different thing at
each tier. `course("apbio", (skill, family, questions per tier), ...)` registers them.
`build_data_bank` in `generate_content.py` writes them after everything else, from a random
stream of their own, to `<lesson>-data.json`, so adding a family changes no other question.
It prefers a new question or a new answer to the same one over new numbers. Every question
carries the tag `data-question`; the course's module sets a number of them aside with
`quotas`, and the app counts those toward their units' shares and shows them last.

`ap_reason.py` and its three modules hold reasoning questions for Physics 1, economics and
Computer Science Principles, registered the same way with the tag `reasoning`. The count in
a row may be a dictionary of tiers. `tools/tests/test_ap_reason.py` checks them: formulas on
numbers, markets by solving them, programs by running them.

A new family also needs a rule in `tools/tests/test_ap_data.py`, which works the key out a
second time from the stored table or figure.

## Adding content by hand or with an AI agent

You can also add lessons/questions as JSON directly under
`content/exams/sat/lessons/{rw,math}/` and `content/exams/sat/questions/{rw,math}/`,
add them to `manifest.json`, then validate + bundle. The prompt files in
`content/prompts/` are written for AI agents and enforce the rules (original content,
one correct answer, rationales, accurate difficulty, machine-checkable math answers,
schema conformance). See `content/validators/README.md`.

## Adding a new exam (AP, PSAT, …)

The model is exam-agnostic and the app already switches between the SAT, the PSAT, the ACT and
thirteen AP courses. **AP courses** are declared in `tools/content_gen/ap_exams.py`: add a
`Course` (units → topic-level skills in teaching order, the multiple-choice section's
layout, seed; give every skill at least three families and an id no other exam uses), write its
question families (`fn(rng, difficulty) -> body`; `ap_core.py` has helpers for numeric
and text choices, tables, passages and hand-written `Item` pools) in a module that
`generate_content.load_families` lists, add a teaching card per skill to
`teaching_ap.py`, then run `python tools/scaffold_exams.py` (writes `exam.yaml` and
`skills.yaml`), generate, validate and bundle. Set `stems=True` when families draw from
data tables, so the same question cannot return with different wrong options. A
course that is mostly vocabulary and applications can be written as **concept tables**
instead: one `concept_gen.topic(skill, title, intro, block, ...)` per topic, where each
line of `block` is `term | definition | situation | second situation | group` (at
least ten lines; no clue may contain its own term). The topic's four question families
and its teaching card are built from the table; list the module in
`ap_exams2.CONCEPT_COURSES`, `generate_content.load_families` and the import at the top
of `teaching_ap2.py`. Write two wrong definitions per term in `wrong_concepts.py`
(`term :: wrong | wrong`, about as long as the real one and never another term's real
definition); history courses keep three wrong descriptions, causes and effects per
development in `wrong_apush.py` / `wrong_world.py`. Questions written one at a time on a
passage (AP English Language, `lang_reading.py` / `lang_writing.py`) are each their own
family, and the course gives those skills their lesson sizes with `Course(tiers=...,
bank=...)`. To add
any other exam by hand:

1. Create `content/exams/<id>/` with `exam.yaml` (id, names, `tagline`, `domains`,
   the `timed_test` module layout, and `scoring` — `sat_1600`, `act_36`, `ap_5` or `percent`
   with optional `composite_domains`) and `skills.yaml` (domains → sections → skills).
   Skill ids shared with an existing exam reuse its generators *and* its mastery.
2. Add an `ExamPlan` to `tools/content_gen/exam_plans.py` listing its `SkillSpec`s
   (kind `family`, `rw_pool`, `reading` or `cross_text`), choice counts, bank sizes and
   any transforms; add teaching cards for new skills.
3. `python tools/generate_content.py --exam <id>`, then validate and bundle. The
   bundler lists every enabled exam in `assets/content/exams.json`, which is all the
   app needs: onboarding offers it, Settings can switch to it, the home path shows one
   track per domain, and the practice test / dashboard use its layout and scale.
4. Say in `EXAMS` (`tools/content_gen/reference_sheets.py`) whether the exam gives a
   reference sheet, then run `python tools/make_reference.py`.
