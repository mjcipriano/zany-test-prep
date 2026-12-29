# Question and answer rules

The rules every question in this app has to meet, and the checks that enforce them.
Read this before writing or generating any content, and run the checklist at the end
before calling a content change done. When a review finds a new kind of problem, add the
rule here and, where a script can catch it, a test in `tools/tests/`.

## 1. Correct, and only one answer correct

- Exactly one choice is right. No second choice can be defended by a careful student.
- Numbers come from code that computes them, never from typing the answer in.
- Facts (dates, laws, definitions, formulas, exam formats) are checked against a source,
  not recalled. Exam formats and unit lists are looked up on the official course page at
  the time of writing, because they change.
- An AP course description marks what the exam leaves out ("Exclusion statement", "Boundary statement", the topic
  notes at the end). Read those before writing for a course, lessons included: we had taught the new pH of a buffer after
  acid is added, "oxidizing agent" and the law of sines in Precalculus. `tools/tests/test_course_scope.py` keeps a list.
- A script cannot judge meaning. Hand-written questions are all read once more after the
  last edit; generated questions are read in samples from every family and tier.
- Every question has an explanation of the right answer and a reason for each wrong one.
  A quotation in a question or explanation must appear in its passage word for word.
- An equation that is solved by squaring is checked at every candidate, the boundary
  included. √(x + k) = x − c was keyed as having one solution when x = c (both sides 0)
  was a second. Draw the numbers so the rejected root is strictly on the wrong side.
- A table that is called linear, quadratic or exponential is built from one rule. A
  slope drawn afresh for every row gave "linear" tables with no constant difference.
- Two options must not be one value written two ways: "6e¹" beside "6e", "(6)·ln" beside
  "6·ln", √(1 + e²ˣ) beside √(1 + (eˣ)²). Write a power of e with `ep()`, a whole
  coefficient without brackets, and watch for a wrong-answer recipe that happens to give
  the right answer for one function (y = eˣ is its own derivative).
- A number that decides the answer is compared as it is printed. An interval end that
  rounds to 0 cannot be called above or below zero: draw again.
- A number put into a sentence or a formula reads as a person would write it: x, not 1x;
  3 − 4, not 3 + −4; x, not x + 0; 1 year; the 23rd term. The helpers are in `util.py`
  (`term`, `joined`, `factor`, `count`, `ordinal`), and `tools/audit/text_faults.py` counts the slips.
- A multiple of π has the π on top: 25π/2 (`util.term()`). "25/2π" reads as 25 over 2π.
- What an explanation says is equal must be equal, or correctly rounded at the precision
  printed. 446.4 is not "= 446" (write ≈), a half rounds up (212.5 to 213), a fall has its
  minus sign or the word "decrease", and an equation is printed with the signs it has.
- "Which exceeds the other by the most" needs something that exceeds: draw again when no
  difference is positive.
- When the answer is a probability, every option lies between 0 and 1 (`prob=True` in
  the statistics helper).
- Each of these has a test in `tools/tests/test_report_fixes.py` that works the answer
  out again from what the question shows.
- **Numbers in a word problem are possible and fit their setting.** Draw the counts first and
  compute the total from them, so that whole numbers reach it. Give every setting its own
  range: one range shared by a truck and a kayak burns 60 gallons a mile, and nobody is 160
  years old, jogs for 8 hours, or pays 25% sales tax. `tools/tests/test_believable_numbers.py`
  draws every older math family and checks speeds, ages, slopes, prices and growth; add a
  rule there for a new kind of setting.

## 2. Wrong answers are written for their own question

- A wrong choice is not the right answer to some other question. Students learn to spot
  "that belongs to a different question" without knowing the material.
- Each wrong choice is a believable mistake: a changed detail, a reversed outcome, a
  common mix-up, the result of a typical slip (sign error, off by one, half or double,
  wrong formula), or a true statement that does not answer the question.
- A wrong choice must never be true of the thing asked about. Check this especially when
  borrowing the real definition of a related term as a "close cousin".
- History: three wrong descriptions, three wrong causes and three wrong effects per
  development (`wrong_apush.py`, `wrong_world.py`, `wrong_euro.py`). Choices that are names come from the
  same period and, above the easy tier, from close by in time.
- Concept tables: two wrong definitions per term (`wrong_concepts.py`). At most one of
  the three wrong definitions shown may be a related term's real definition.
- New concept courses go further (`wrong_more.py`, one `wrong_more_<course>.py` each): a
  third wrong definition and three near-miss situations for every term, so a question
  answered by a definition or a situation borrows nothing. A near miss shares the
  setting or the surface of the idea and lacks what defines it. It must not be a fair
  example of the term: a scene that shows the term's opposite in passing, or a special
  case of it, is a fair example. Written at the same length as the real situations,
  with one near miss longer than both of them for most terms; the first draft is
  always too short (right answer longest in 55 to 72% of cases across five courses).
- A third wrong definition written without looking at the first two repeats one of them
  about one time in six. Compare before keeping it (`nstat.py` in the session notes;
  the tests require three distinct ones).
- A written wrong definition never copies or paraphrases the real definition of another
  term in the same course. The engine already offers that real definition as the third
  wrong choice, so a copy gives two near-identical choices, and the question can fail to
  build.
- A wrong cause must not be something that did contribute, even indirectly. If a
  historian could defend it, replace it.
- No always-wrong catch-all ("Cannot be determined", "None of the above").
- Known gap: in the four courses released before `wrong_more.py` (Psychology, Human
  Geography, U.S. Government, Biology), "which situation illustrates X" questions still
  use situations written for other terms.

## 3. Nothing but knowledge points to the answer

- Position: right answers are spread evenly over A to D (or A to E).
- Length: across an exam the right answer is the longest choice, and the shortest, no
  more often than chance plus 0.08. Write wrong choices about as long as the right one,
  some longer. Check after every edit; the first draft is usually too short.
- Length again, per family: the averages of an exam and of a skill hide a family. "Its"
  beside "it's / their / they're" was the shortest option in 73% of one family's
  questions while the SAT as a whole stood at 27%. Run `python3
  tools/audit/quality_report.py --families`; `tools/tests/test_length_tells.py` holds
  every Reading and Writing family to a third (0.40 in one tier) and the families of
  other modules to 0.40, and names the three that are still above it. Write a pool of wrong answers that
  has some shorter and some longer than the right one, and let `rw_gen.by_length` choose
  among them. A shorter wrong answer breaks the grammar or loses the meaning.
- Length again, per tier: `ex_interpret` read .45 for the family and was the shortest option in
  every hard question. A family with its own text at each tier is measured at each tier.
- Shape: the right answer is not the only noun phrase among clauses, or the only option
  with a different opening. Offer the same noun phrase in a form that fails.
- Wording: the right answer does not share a first word, a hedge ("often", "may"), a
  grammatical fit with the stem, or a level of detail that the others lack. Extreme words
  ("always", "never") are not reserved for wrong answers.
- Direction: when a question asks which fact goes against a claim, at least one wrong option
  goes against it too and misreads the table (the years reversed, another row's numbers). In
  v3.20.0 the right answer was the only option that said "fell" when the claim said "rose", in
  all 559 such questions, so none of them needed the table. Offer true facts that agree with
  the claim as well, a smaller change in the same direction among them.
  `tools/tests/test_table_claims.py` reads every option back against the table.
- Form: every form that a type offers is right in some of its questions. Until v3.21 the semicolon
  before "however", the only verb of its number and the simplest of four openings were right every
  time, so ten questions taught the eleventh. Write contexts in which each of the same four options
  is right (a time in the sentence that rules out a verb of the right number; an adverb that
  interrupts one clause) and draw the context first. `tools/tests/test_rw_tells.py` learns the
  answers from the form of the options alone and must stay near chance for two live options; for
  evidence questions the limit is 0.45.
- A reason that would fit any wrong option ("This is accurate, but it does not ...") is not a reason.
  Say what the option does instead of the goal, or what it leaves out.
- A usage that careful writers accept is never offered as an error. The official lists and answer
  explanations decide what is asked (`docs/fact-checks/v320-grammar.md`, `v321-satrw.md`).
- Numbers: the right answer is not usually the smallest, the largest or the middle value.
  Calculation families pass their wrong answers through `ap_core.by_rank`, which picks
  three so the right answer's rank is spread. It uses the family's own wrong answers
  first and adds a plain slip (double, half, a misplaced decimal point; off by one for a
  program's output) only on a side where the family wrote too few.
- Hand-written sets go wrong in the same way every time: the first draft makes the right
  answer the longest in more than half the questions. Measure before generating, and
  lengthen wrong answers with a real, specific detail, not padding.
- The four choices are the same kind of thing: all sentences or all phrases, all in the
  same units.

- A family whose numbers can make two answers equal must redraw (`ap_core.retrying`),
  and is tested with hundreds of draws per tier, not a handful. Rare collisions do not
  show up in twenty.
- `by_rank` fills a short side with the answer doubled, halved, moved a decimal place or
  one step away. Three things follow. A question that asks "about how many" or "about
  what percent" must not be left with a filler close enough to be about right (5 beside
  4 when the exact figure is 4.6): redraw (`stats_figures._apart`). A probability must
  not be offered above 1, or a count above the number of trials (`_capped`). And where
  the answer is one of a few small whole numbers, write wrong answers on both sides of
  it, or it will usually be the smallest choice.
- When the choices are labelled things in the figure (Point A to Point D), every label
  must be able to be the answer. Labelling the two ends of a pattern as A and D left the
  answer always B or C.
- When each option has two parts (Situation 1 is X; Situation 2 is Y), lay the options
  out as a two-by-two grid, so every name appears twice in its place. Changing one part
  per wrong option made the key the option whose parts recurred most: all 673 such
  questions could be answered without reading them.
- Text the app writes is in American spelling (labeled, canceled, centered, color).
  Quotations from British authors keep theirs.

## 4. Easy, medium and hard are different

- A harder tier asks for more steps, less familiar material, closer wrong answers or a
  harder passage. It is not the same question with bigger numbers.
- A question family listed in more than one tier must change with `difficulty`.
- At least 0.7 of each tier uses question forms the other tiers do not.
- In concept courses the wrong answers get closer as the tier rises: unrelated terms at
  easy, terms from the same group at hard.

## 5. Variety, and few repeats

- No question appears twice in an exam. In concept and history courses a stem appears
  once (`stems=True`).
- Each skill has a practice bank beyond its lessons where the questions are generated.
  Hand-written skills state their size honestly in `docs/roadmap.md`.
- Prompts for the same idea vary in wording. Names, settings and numbers vary.

- No question is on two tests of the SAT suite (SAT, PSAT/NMSQT, PSAT 8/9), and no text is
  read on two of them: until v3.20.0 a third of the PSAT's questions were also in the SAT
  course. Two questions are the same if they ask the same thing of the same text or data,
  whatever the wrong options are (`tools/content_gen/suite_split.py` shares the questions
  out; the validator compares the three tests).
- A test holds only what its own framework lists. A topic that the SAT has and a PSAT leaves
  out is kept out of that PSAT's questions, lessons and practice tests.
  Scope is read in Appendix B of the framework, in the test's own column: the summary
  tables and the "What's on the test" web pages name topics that the column leaves out
  (docs/fact-checks/v320-psat.md). A topic no column has (pronoun case, parallel structure,
  Concision) may have lessons on the SAT but is not dealt in a practice test.

## 6. Passages

- Written for the app, or public domain in the United States (in 2026: first published in 1930 or earlier; the line moves a year every January, so check it, and record each text's first publication year and where you read it) and credited by
  author and title. Never text from a real exam or a copyrighted book, article or poem.
- A passage written in an older style says so in its source line.
- Passages should not read as machine-written: a particular person in a particular
  place, concrete details and numbers, plain words, sentences of different lengths, a
  point of view. No stock phrases, no lists of three for rhythm, no moral at the end.
- A passage has to be worth reading. If it is dull, rewrite it.
- Student drafts for revision questions have numbered sentences and planned faults.
- A passage's questions are tagged `passage-set:<id>` when the practice test should deal
  them together.
- When an item offers the simple past as a wrong answer to a present-perfect one, the
  time phrase must begin with "since". With "for several years" the simple past is also
  correct English ("it seemed fragile for several years"), so the item has two answers
  (ACT report G8; 19 questions across four exams were rewritten).
- AP English Language sets of the exam's length (`lang_reading2.py`, `lang_writing2.py`, built
  whole by `lang_sets.py`): a passage of 550 to 850 words with twelve questions in the order of
  the text, or a draft of 250 to 350 words with eight, two for each writing category. The
  passage starts with a line of background in square brackets. The app numbers the paragraphs
  itself and gives no number to one that is wholly in square brackets (`passage_panel.dart`),
  so never type paragraph numbers, and look at a rendered question: the first draft of these
  sets showed two sets of numbers that disagreed. The title line holds about 60 characters.
- A wrong option in a draft question is a sentence a careful student might really write: on the
  topic, true, and failing for one reason that its note can state. An insult to the reader or a
  fact about something else is thrown out at sight (blind reading of December 2026).
- Every wrong option has a note of its own, about this option in this text. Until v3.21 the short AP Lang sets
  shared eight notes ("The passage does not support that reading ...") among 540 options, which teaches nothing.
- A claim that a draft's evidence is said to support says no more than the evidence does. "One of the cheapest ways to
  protect people from heat" was keyed for two temperatures that say nothing about cost.
- Drafts by different students sound different. Nine drafts with the same plan (a relative, one
  poll, a fair concession, a short last line) read as one practised columnist.
- A sentence offered to replace or join another in a draft is read with the sentence after it:
  in the first draft "It lost the only reporter" had lost its "It" once sentence 1 was replaced.
- Single-question short texts for the SAT suite (`short_texts.py`): 25 to 150 words; the
  item states its own tier; the right answer is written first and shuffled by the
  builder; every wrong answer has its own note. In a notes question the wrong answers
  are accurate sentences from the same notes that miss the goal, and none is word for
  word the right answer of the sibling question on the same notes.
- Before writing a new batch of short texts, list the titles and topics of the earlier
  batches and stay off them: the second batch first repeated four topics of the first
  (lichens as clocks, wolves and willows, the Antikythera mechanism, birds singing over
  noise) and each had to be replaced. A new batch goes after the old ones in
  `short_texts.bodies`, never into the old lists, so the earlier questions keep their
  ids and their order of options.
- Measure both ends of rule 3 for a new batch: the right answer should be the shortest
  option about as often as it is the longest. A batch written to avoid "longest" drifts
  toward "never the shortest", which gives the answer away as surely.
- Two short texts with one question (`PAIRS`): each text 25 to 80 words, at most 150
  together; the question names who in Text 2 is responding and to what in Text 1; wrong
  answers overstate the disagreement, reverse the two positions, or state something
  neither text says.
- 150 words is the official limit for the text of one question, both texts of a pair together, and a word counts as
  six characters. It holds for every pair of the suite (`test_passages.py`); 13 pairs of about 200 words were cut to it.
- Each text of a pair speaks for itself. "The bans do reduce litter, this author agrees" is a summary, not a
  voice. When a question asks what the authors disagree about, a wrong option is something that one of them says and
  the other does not deny, or that neither takes up; "museums display objects that visitors can come to see" tests nothing.
- A note on a word question says what the other sense would fit ("A plumber lags a pipe by wrapping it"), not that the
  sense "is not meant". When a passage is reworded, its notes are read again: `tools/tests/test_passage_quotes.py` finds
  the ones that quote words the passage no longer has.
- A figure from a famous study is taken from the study's own table. "A second mint raises tips by 23 percent" is
  repeated everywhere; by accounts of its table, tips were 23 percent of the bill, a rise of 21 (`fact-checks/v321-sat-texts.md`).
- ACT English essays (`act_essays.py`): about 250 to 340 words in five paragraphs, ten
  questions in the mix 4 Conventions, 2 Knowledge of Language, 4 Production of Writing.
  A tested portion is written `[3: wording as written]`, a point in the text `[3]`,
  and sentences are numbered `(1)` only where a question is about their order. Markers
  run in the order of the questions. Options are authored in their final order with NO
  CHANGE first; within an essay each letter is right two or three times and NO CHANGE is
  right twice. Read the essay with every right answer in place (`act_essays.corrected`)
  before generating: it must read as clean prose. A pronoun question needs one possible
  antecedent: the first draft asked about "them" where both "the plot" and "the plants"
  could be meant, and was rewritten.
  Knowledge of Language means concision, a precise word, tone, or style; a commonly confused
  word counts as Conventions, and the enhanced ACT has no question on idiom alone ("opposed to").
- ACT Reading sets (`passages_long_sets.py`, `passages_long_sets2.py`): each question has one of the
  kinds in `passages_long.KINDS`, which are ACT's own question forms, and over all sets the three
  reporting categories keep their official shares (a test counts them). What a note or an option
  puts in quotation marks must stand in the passage word for word (a test reads them back).
- When a "should the writer add this sentence" question is keyed Yes, read the sentence
  after the insertion point with the addition in place: a pronoun there ("It does not
  explain ...") must still point to what it pointed to before.
- ACT Science passage sets (`act_science_sets.py`, `act_science_sets2.py`; a graph is drawn from
  the same numbers the test recomputes from, and its key values sit on or near a gridline): an introduction, two or three tables,
  six questions, and at least one question that needs two tables or two experiments.
  Where two experiments share a trial (5% sucrose at 35°C; 1.0 cm of wool), the shared
  trial has the same result in both tables, and a question may ask the student to find
  it. Every number a key rests on is recomputed from the tables in
  `tools/tests/test_act_science_sets.py`; add the check when adding a set. Options that
  are numbers go in ascending order.
- A time cue must fit one tense only. "Each day", "Routinely", "Every spring" and "Soon"
  fit the past as well as the present or future ("Each day the farmers explored ..."), so
  every option in a different tense was a second right answer (SAT report; 111 questions).
  The cues in `rw_extra._VT_TIME` now name the present or the future outright.
- Reported speech: after "said that", English allows either tense ("said that the train
  is late" is standard), and a general truth may shift back or stay. A question on it
  needs an anchor that leaves one tense: a past time named in the sentence ("the day
  before", "in 1210"), or a present reporting verb for a general truth
  (`rw_extra._REPORTED`; 319 questions were rewritten).
- Stay off usage that careful writers dispute; an option that a dictionary accepts is not a
  wrong answer. Not asked, or not offered as an error: a verb after "neither of the",
  "either of the", "none of the", "more than one of the" or "one of the people who";
  "only" before the verb; "different than"; "between" with three; "anxious" for "eager";
  "if I was"; a singular "they"; commas around a list that has commas of its own; the
  simple present for a planned future ("Tomorrow the pilot travels"); "will" for a habit
  ("Most afternoons, students will skate"). The searches behind
  the list are in `docs/fact-checks/v320-grammar.md`.
- A wrong opening for a sentence must not be a good subordinate clause. "After volunteers
  had restored it, the old carousel reopened" was offered as a dangling modifier.
- A noun placed as bait between a pronoun and its antecedent must not be able to do what the
  sentence says: "the startup of the two founders ... they moved" let "they" mean the
  founders. The same goes for bait in the sentence before.
- A concession item ("Although A, B") is wrong if "Because A, B" also makes sense:
  "the museum is free / it relies entirely on donations" did, and so did the glacier and
  the greener valley. Read each pair with "Because" before keeping it.
- A new hand-written set is answered blind before release, with `tools/dev/blind_sheet.py`,
  by a reader who has not seen the keys, who also writes down every doubt. In the first
  such reading all 610 keys held, and the doubts found six flaws that the comparison
  could not: a wrong option that was also standard English ("the vividest of all the
  reds"), a sentence that fitted two places in its paragraph, a stem that miscounted the
  sentences it asked about (`docs/second-reading.md`).
- Facts are looked up, not remembered. Each hand-written claim about the real world is
  checked against a source and entered in `docs/fact-checks.md`; where the source says
  less than the draft, the draft is cut down to the source. A finding that follows the
  shape of a real study but is not confirmed is given to an invented researcher, not
  stated as what "experiments show".

## 7. Concept tables

- A family whose right answer is the same in every draw ("Site 5", "$100 billion") is a
  tell. Sample 200 draws per tier and count the distinct right answers.
- A family used by two skills (a topic and a graphs-only skill) needs enough distinct
  items for both, or the validator finds the same question twice. Cosmetic variety (a
  product name in the caption) hides duplicates from the check and not from the
  student: remove it.
- A question that could be asking for a cause or for an effect is rewritten until it
  can only be one.

- A term never appears in its own definition or situation.
- Every pair of terms that one situation could illustrate is listed in the module's
  `OVERLAPS`, so the two are never offered against each other.
- Situations are concrete cases, one or two sentences, that fit one term only.
- Two wrong options never say the same thing in other words ("the same quantity whatever the price" beside "a
  vertical line"): a student strikes out both at once. Compare meanings, not wording.
- A special case and the wider term are not offered against each other: a supply that does not respond at all is
  "perfectly inelastic" and also "inelastic"; consumer surplus is also a "surplus".

- Public-domain texts are extracted by script from a Project Gutenberg edition
  (`lit_texts.py`), never typed from memory, and the title line carries the year. A test
  checks that every quotation in a question occurs in its text.
- A text written for the app says so in its title line ("Written for this app, 2026") and
  imitates no named writer. In a hard AP Literature set, one wrong option of each question
  is a reading that is partly true, and its note says which part; a line number is checked
  against the line (`tools/tests/test_lit3.py`).
- Every AP Literature reading question carries the code of its skill in the course description ("pm4.C"),
  and `content/coverage/aplit.json` counts them. The exam does not ask for the name of a form, a meter or a
  rhyme scheme, so no question does: ask what the pattern does for the poem (`tools/tests/test_lit_skills.py`).

## 8. Teaching

- Every skill has a mini-lesson (2 to 5 screens) that teaches the method and ends with a
  worked example. The example must agree with the questions that follow.

## 9. The exam is described honestly

- Question count, minutes, number of choices and units follow the real exam.
- The practice-test intro and `docs/roadmap.md` say what is different or missing
  (free-response sections, listening, essays, small pools).
- A practice test deals what the real section holds: sets by kind and size, and a fixed
  number of special questions (`sets` and `quotas` on the course's module; AP Lit, AP
  Lang and AP CSP use them).
- Every figure carries an `alt` description, and text drawn inside a figure uses the
  app's font. A new kind of screen is looked at as a rendered screenshot before it is
  called done: the graph labels were black boxes in the first render, and a program
  line cut off at the card's edge looked complete until a scroll bar was added.
- Before adding a kind of graph or question to a course, read the current course
  description for it. The Statistics course that starts with the May 2027 exam dropped
  cumulative frequency graphs, influential points and transformations, so none of the
  Statistics graphs ask for them.
- A right answer names only what its passage shows. "Rank, economy, religion" was keyed
  for an excerpt of *Middlemarch* that stops before the novel turns to religion.
- A fact stated in a passage written for the app is checked against a source when it
  carries a number or a date. Where historians disagree, the passage says so or takes
  the better-supported figure.

## 10. The build is reproducible

- The same commit produces the same content every time. Never iterate over a `set` (its
  order changes from run to run); sort it first. `DeterminismTests` runs the generators
  under two hash seeds and compares.
- After changing shared generator code (`ap_core`, `concept_gen`, `registry`, a course
  class), regenerate every exam with `python3 tools/generate_content.py` and read
  `git status`. Any exam whose files change is checked and bumped in that release.
  Regenerating one exam with `--exam` leaves the others stale without saying so.

## 11. Figures

- Where the real exam would show a graph or a diagram, the question shows one. A curve,
  a circuit or a food web is not replaced by a sentence that describes it.
- Figures are built with `tools/content_gen/figures.py` (`curve`, `histogram`,
  `boxplot`, `free_body`, `circuit`, `food_web`, `layers`, `tree` and the rest), not
  written out as dicts by hand. The builder checks the figure and writes its `alt`
  description; `docs/content.md` has the schema.
- The numbers in the figure and the right answer come from the same variables. A value
  the student has to read lies on a grid line or a tick, and the question asks for no
  more precision than the figure shows.
- The `alt` text lets someone who cannot see the figure answer the question: it gives
  every value and relationship the figure shows, and it starts with the data, not with
  a phrase shared by all figures of the type (the duplicate check reads its first
  words). It says what is drawn, not what it means: it never states the answer in a
  way the figure does not.
- Nothing in a question depends on colour. Colours change between the light and the
  dark theme, and some students cannot tell them apart. A prompt names a line by its
  label ("curve ATC", "the dashed line"), never "the purple line"; every line, bar
  series and region has a label, a legend entry or a pattern.
- A figure is read on a phone. Names inside it are short: a symbol on a force arrow, a
  number or one word in a Venn region, at most four series, category names of one or
  two words. What a symbol stands for goes in the prompt or the caption. If a builder
  refuses a label as too long, shorten the label; do not shrink the figure.
- Text inside a figure is drawn in the app's font. Subscript digits and arrow
  characters show as empty boxes in the headless previews (a phone supplies them from
  its own fonts), so a label written with them cannot be checked before release:
  prefer "R1", "CO2" and an arrow element or a word.
- A fact shown in a figure (the height of a layer, the order of a model's zones, a
  trait on a cladogram) is checked against a source like any other fact. The drawing
  and its data are ours: no figure is copied from an exam or a textbook.
- A family that draws figures varies the data, not only the caption, and its tiers
  differ in what is asked of the figure (read a value; compare or combine two
  readings; reason about a shift, an area or a missing part), as rule 4 requires.
- A new type of figure, or a figure laid out in a new way, is added to
  `tools/make_figures_demo.py`, rendered with the Screenshots workflow
  (`build/previews/figure_<name>.png`) and looked at in the light and the dark theme
  before release: labels that overlap, text cut off at the edge and symbols that
  cannot be recognised do not show up in a test that only checks for exceptions.
- What a shade means is said without "darker" or "lighter". A light fill in the light
  theme is a dark one in the dark theme: write "unshaded", "the strongest shading" and
  "the class the key shows", and give the map a key.
- A number that counts things in the figure (provinces in a class, dots in a region) is
  offered among numbers that could be counts there: four whole numbers in a row inside
  the possible range, with the right one at a random place. The general filler for
  numeric options (double, half, a shifted decimal point) would offer "1.5 provinces" or
  eight provinces out of six.
- Two figures that show the same data are the same drawing. Whatever is random only for
  looks (the wander of a border, where dots fall inside a region) is drawn from a
  generator seeded with the data, not from the question's own stream; otherwise the bank
  holds the same question twice with a different wobble.
- A wrong statement is not the right one turned round. "A is higher than B" beside "B is
  higher than A" tells the student that one of the pair is the answer; compare another
  pair in the wrong option.
- The options alone must not give the point away: three points in one corner of the plane and
  the right one in another can be told apart without the graph. Put a wrong point near the
  right one and the others far from each other.
- "Which form displays the minimum as a constant?" needs numbers of which no other form shows
  the same one by chance: 3(x + 8)² − 3 beside 3x² + 48x + 189 shows a 3 in both. Draw again.
- An axis title is short where the tick labels are wide. The title of the vertical axis is
  drawn beside the middle tick: beside "1,000" on a tenfold scale it has room for one
  word ("Survivors", "y"), and the unit goes in the prompt and the caption.
- Tick labels that are fractions of π need room: seven across a graph, not nine.
- A label for an arrow that runs between two boxes close together goes outside the pair
  (`label_offset`), not on the arrow, where it lies across both boxes.
- When one name in a stack is hidden for the student to supply, the whole stack is drawn:
  with a layer left out, the hidden one could be either of two.
- Names placed beside points (towns on a map) are tested against each other: a name
  written to the right of one point and a name written to the left of the next meet in
  the middle. A name inside an outline whose top edge slopes hangs from the lowest point
  of that edge, not from the highest corner.
- A table is read on a phone too. One wider than the screen scrolls sideways and hides
  its last column: keep a three-column table to about 34 characters across its widest
  row (short names in the cells, the units and the reading order in the caption and the
  prompt), and look at it rendered as a whole question.
- A letter set on a small region has no plate behind it, and a question that is read off
  the shading letters only regions large enough to show shading around the letter.
- A key with two entries places the second after the words of the first, not at a fixed
  place.
- Drawn data must be possible: parts of a whole add to 100% with none below zero, a
  "majority" is never a tie, and "1 point" is singular. Three such slips in v3.17.0 were
  found only by reading the stored tables and by a test that worked each key out again
  without the generator (`tools/tests/test_ap_data.py`). Write that test for every family
  whose answer comes from its numbers.
- In a "claim, because reason" question the false reason must be false, or plainly beside
  the point. A true reason that is only incomplete can be defended ("her energy increases,
  because no outside torque acts on her").
- Two wrong options that mean the same thing ("item ≥ 6" and "NOT(item < 6)") rule each
  other out and give the answer away. In a "how many should it hire or make" question,
  check that doing nothing is not better.
- A table fits a phone without scrolling sideways: at most four short columns after the row
  names. Headers are one word; units and explanations go in the caption, which wraps.
  Where two curves share a graph, only the second is dashed.
- A map of real places takes its outlines from a source whose licence allows bundling
  (Natural Earth is in the public domain) and records the source beside the data. Its
  borders have a date: today's outlines are not used for a map of the past. Every fact on
  it (who is a member, since when) is typed from the body's own page, with the month, and
  a second time in the check. The `alt` names the shaded states and says which members
  are too small to show; no question turns on a state the map cannot show.
- A map of the past is drawn only when its borders can be right. Today's outlines serve
  when the borders asked about have not moved (the states of 1861 that exist today) and
  what has moved can be undone by joining outlines (West Virginia into Virginia, the
  later states into one area of territories with no lines inside it). A border that
  would have to be invented is a reason not to draw the map.
- Maps of 1300 to 1955 come from `history_maps.py`, whose outlines were checked for their date
  (`docs/fact-checks/v320-images.md`). Read that map's part of the file before writing a
  question: it lists what is drawn together (vassals with their overlord), what is left out
  and which borders are approximate. No question turns on those.
- Areas on these maps are "striped", "solid" or "unshaded", in the prompt, the key and the
  notes. The sea is gray, so an unshaded state is not taken for water.
- A picture used as a source is one its holder marks as free to use, published before 1931 or
  made by the U.S. government, with its ledger entry (`docs/content.md`, Picture sources).
  It is readable at 360 points; its `alt` gives every detail a question asks about and every
  word that can be read, and does not say what the picture means.
- A map family used in a second course carries that course's tags, not the first's, and
  shares its place in the topic with an existing family when the topic has one map's
  worth of facts: one question in nine, not one in four.
- "Every figure was looked at" means every distinct figure in the generated content,
  rendered by the app's own code, not one draw per family. A sample finds the faults of
  a layout; the faults of one unlucky draw (a long name, a short list) need them all.
- A map is of an invented place unless its outline and every figure on it have been
  checked against a source. Invented names do not sound like real countries or states.
  The `alt` of a map does not name the kind of map when a question asks for the kind.
- The length warning counts a tie for longest as a share. Four options of one length
  give a guesser nothing; the validator counts a k-way tie as 1/k and warns above a
  third.
- Known gap: the geometry figures of the first exams (`right_triangle`, `rect`,
  `circle`, `box`, `cylinder`, `scatter`) carry no `alt` text; their prompts state the
  measurements. The validator counts them (`figures_without_alt`) and requires `alt`
  on every graph and diagram.

## Rules from the second readings of December 2026

- **A set of questions on one source** never lets one question answer another: no wrong
  option names the event that is the next question's answer, and the stem of one does not
  state the answer of another. The right letters of a set are drawn independently.
- **Numeric options:** no option is ruled out by its sign alone, by being negative where a
  length or a count is asked, or by being the only whole number; the right answer is not
  always the largest or the smallest. "Farthest" and "greatest" need more than one candidate.
  Every option uses the number the question asks about, and P-values are ranked by P, not by t.
- **A question of several steps** joins ideas; it is not one idea with more arithmetic. Its
  setting must be possible: check speeds, prices, sizes, and that a printed P-value or margin
  of error fits the printed sample size.
- **Every wrong option has its own note** that says what choosing it would mean in this
  question. "This is accurate, but does not..." repeated is not a note.
- **A wrong cause must be wrong.** An option that a historian could defend as a contributing
  cause is replaced.
- **Invented people** have ordinary names; double-barreled surnames in every text read as
  machine-written. Texts and model answers do not end on a maxim, and "not X but Y" is rare.
- **Free response:** the rubric accepts every correct method and says so; it names the common
  answer that does not earn the point; a later part says whether it accepts work that follows
  from an earlier slip. The model answer earns every row, and a quotation in it is checked.
- **A table fits a phone:** about 320 by the estimate in `test_ap_data.py`. Put the long
  names in rows and the short ones in columns. A chart with nine years is a line graph: bar
  labels break when a slot is narrower than the word.
- **A folded list of sources** shows only titles, so every part of a set of four or more has
  one, and it does not clash with the numbers the task uses ("Source 2").

## Typed questions (SAT, PSAT/NMSQT, PSAT 8/9)

- A quarter of the math in every skill and tier has no options (`typed_gen.py`). The ACT has
  none. A new math skill needs typed families at every tier, at least two.
- The stem is written for typing. It never says "which of the following", "approximately" or
  "closest", and it names the unit: "in dollars", "in degrees", "by what percent". An answer
  with π is asked for as the k in kπ.
- The key fits the field: five characters, or six with a minus sign. It is exact. An option can
  be an amount rounded to the cent; a typed key cannot, because a student who cuts off instead
  of rounding would be marked wrong. Draw again when a price does not come out in whole cents.
- "How many miles at most" has no whole-number answer, because a mile can be driven in part.
  Options hide that; a typed question does not. Count things that come whole.
- "What is one solution ...?" is fair when several answers are right. All of them go in
  `accepted`, the explanation names them all, and it says to type only one.
- A family's wrong answers become `mistakes`, each with its note. "Check your arithmetic" is
  not worth a note.
- A note says what the wrong number is, in the question's own numbers ("This is y at the other
  solution, where x = −3"), not in a formula with letters that the question does not show.
- Numbers of 1,000 and more have a comma in the prompt, the explanation and the notes
  (`util.grouped`). Years do not.
- The explanation ends in a form that fits the answer field. If the key cannot be typed as the
  explanation writes it (168/25), it says what to type (6.72).

## A second right option

- No wrong option says the same as the right one in other words: a list in another order ("6 and 0"
  beside "0 and 6"), an expression in another form, an equation solved for the other letter.
  `tools/audit/twins.py` looks for these in every exam. December 2026: 57 shipped questions had one.
- A question that wants one particular form or order says so ("in factored form", "from top to
  bottom"); then an equal option is a fair trap, and the check leaves it alone.
- Judge every option from the prompt, not only the key: a family is solved when exactly one option
  passes (`tools/tests/test_gaps_solved.py` is an example). Checking only the key missed all 57.
- Two estimates whose ranges overlap a little may still differ. Ask only when the gap is within one
  margin of error or beyond both, and give each sample a margin that its size can have.

## Rules from the review of ACT Science (December 2026)

- **No form of option is always wrong.** "The values are tied", "It would never reach it", "Neither; both were the same"
  and "the color of the wires" were offered in every question of their family and never right, so they left three
  options, and often two. Count, over a few hundred draws, how often each kind of option is right (numbers replaced by
  one sign); a kind that is offered in one question of seven or more has to be right sometimes, or go.
- **One right answer said in one way for every draw is a tell** ("Serve as a control ..."). Write three, of different
  lengths, and more wrong ones than are needed, and let the length choose among them (`science_gen._by_length`).
- **Two names for one thing are two right answers.** "The trial at 0 µg/mL" and "the trial with the greatest count" were the
  same trial wherever the treatment lowers the result.
- **No wrong range may share part of the right one.** "Between 5.3 cm and 7.2 cm" is true whenever "between 5.3 cm and
  6.2 cm" is. Ranges may touch at an end and no more. In the same way 0.503 is "approximately half" and also "more than
  half": do not offer both.
- **A number beside a label must fit the label.** Volumes under "0.10 M base" came from a base drawn at random; a turbine
  with 0.5 m blades gave more power than the wind holds. Work one row out by hand for every labeled condition.
- **No ratio, percent change or "twice" of a temperature in °C or of a pH.** Their zero is not "none".
- **A finding that is to support one view must fit that view's stage of events.** Butterflies missing on arrival at the
  winter forest do not show deaths in winter.

## Rules from the blind reading of the grammar types (December 2026)

- **Every combination a type can draw must make sense:** the subject can do what the verb says, the time phrase fits, and the
  sentences around the blank belong to that row. General filler ("It was the best news of the week") fits almost nothing.
- **Look for the second reading of a wrong option.** "The jury has to choose" is English, "our musicians" can be thanked, and two
  very short clauses may do without the comma.
- **Measure length over the distinct questions,** not only over draws: the bank keeps each question once, so a kind with few
  rows shrinks and the shares move.

## Checklist before a content change is done

```bash
python3 tools/generate_content.py --exam <id>       # after: rm -rf content/exams/<id>/{lessons,questions}
python3 tools/generate_content.py                   # before release: every exam; nothing else may change
python3 tools/validate_content.py --exam <id>       # must print "all content checks passed"
python3 tools/build_bundle.py --bump                # once per release; see below
python3 tools/audit/automated_checks.py --strict    # answer keys and explanations recomputed, every exam (CI gate)
python3 tools/audit/quality_report.py --exam <id> --tells   # position, length, rank, tier forms
python3 tools/audit/borrowed.py <id> ...            # wrong choices that are another question's answer
python3 tools/dev/run_tests.py                      # thresholds for all of the above
dart format --output=none --set-exit-if-changed . && dart analyze lib test integration_test
```

1. Every rule above, by reading: all hand-written questions; a sample of every generated
   family at every tier.
2. The commands above, all passing. Record the length and borrowed figures in
   `PROGRESS.md`.
3. New tables or hand-written sets get a test that keeps them complete, distinct from
   real answers and balanced in length (see `tools/tests/test_wrong_answers.py` and
   `tools/tests/test_batch3.py`).
4. One version bump per release: `git checkout master -- content/exams/<released>/exam.yaml
   content/exams/<released>/content.lock.json`, then `build_bundle.py --bump`. A new exam
   starts at 1.0.0 (delete its `content.lock.json` before the last build).
5. A new exam also needs: `Course(...)` in `ap_exams.py` / `ap_exams2.py`,
   `tools/scaffold_exams.py <id>`, `EXAM_ORDER` and `EXAM_GROUPS` in `build_bundle.py`,
   icons in `lib/features/home/skill_icons.dart`, the exam lists in
   `test/unit/ap_exams_test.dart`, `test/unit/skill_icons_test.dart` and
   `tools/tests/test_ap_courses2.py` or `test_batch3.py`, the generator's name in
   `tools/generate_content.py` (and in `teaching_ap2.py` if it has its own cards), the last exam in
   `test/a11y/exam_switcher_scroll_test.dart`, and `README.md`, `PROGRESS.md`,
   `docs/roadmap.md`.
6. A new kind of screen (a new stimulus, a long title) is rendered with the Screenshots
   workflow and looked at before release.
7. Report what was not done or not checked.
