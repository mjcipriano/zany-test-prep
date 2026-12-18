# Brief for an exam evaluator (read all of this first)

You are evaluating ONE exam's practice content in an offline phone app called Zany Test
Prep. The owner wants to know, for each exam: is the content complete, and is it
appropriate for that exam? Your findings go into a gap report that will plan future
work. You have not seen how the content was made, and that is on purpose: judge it as an
outside reviewer who knows the real exam well.

Today is 18 December 2026. Students using the app are preparing for the next sitting of
the exam (AP exams in May 2027; SAT, PSAT and ACT sittings in the 2026-27 school year).
Evaluate against the specification that is in force for THAT sitting.

## What the app is

- Repository (read-only for you): `/home/claude/zany-test-prep`.
- An exam lives in `content/exams/<id>/`: `exam.yaml` (settings, timed-test layout),
  `skills.yaml` (the skill tree), `lessons/` (short teaching screens), `questions/`
  (JSON files, each a list of questions).
- Every question is multiple choice with four options and one correct answer
  (`correct_choice`), an `explanation`, a `difficulty` (easy, medium, hard), a `skill`
  and often a `subskill`. Some carry a `stimulus`: a passage (`text`), paired passages,
  a `table`, or a `figure` (a drawn graph or diagram; its `alt` text describes it).
- Questions are produced by Python generators in `tools/content_gen/` (templates filled
  from data), so one "family" yields many similar questions. Large counts therefore do
  not by themselves mean wide coverage: look at how many distinct things are asked.
- The app has no free-response, essay, grid-in or spoken tasks, and no calculator or
  reference-sheet tool. Treat "no free response" as ONE known gap per exam: say how much
  of the real exam score it leaves untrained and what a realistic substitute could be,
  then move on. Do not pad the report with it.
- The project's own list of known limits is in `docs/roadmap.md`; the rules its
  questions must follow are in `docs/question-rules.md`. Your context pack quotes the
  roadmap lines for your exam. Check them, add to them, and say where you disagree.

## Your context pack

`/tmp/gaps/context/<id>.md` (path given in your task) holds: the exam's settings, every
skill with its question counts and how many carry figures, tables or passages, the skill
tree, the roadmap's known limits, and about 50 questions drawn at random with answers.
Read it fully before anything else. Then read more of the real content yourself: at
least 40 further questions chosen by you from the files (spread over the units, and over
easy, medium and hard), and at least 6 lessons. A quick way to print questions:

    python3 - <<'E'
    import json,glob,random
    fs=sorted(glob.glob('/home/claude/zany-test-prep/content/exams/<id>/questions/**/*.json',recursive=True))
    random.seed(3)
    for f in random.sample(fs,8):
        for q in random.sample(json.load(open(f)),2):
            print(q['question_id'],q['skill'],q['difficulty']); print(json.dumps(q.get('stimulus'),ensure_ascii=False)[:600]); print(q['prompt'])
            for c in q['choices']: print('  ','*' if c['id']==q['correct_choice'] else '-',c['text'])
            print('  why:',q['explanation'],'\n')
    E

## The official specification

Find and read the current official specification from the exam's owner (College Board
for AP, SAT and PSAT; ACT, Inc. for the ACT): the Course and Exam Description or test
specification, the exam page that gives sections, question counts, timing, weights and
question formats, and any notice of changes taking effect for the sitting above.

- Use WebSearch first, then WebFetch on URLs that the search returned (WebFetch refuses
  URLs it has not seen in a search result or an earlier fetch). Official pages first
  (apcentral.collegeboard.org, apstudents.collegeboard.org, satsuite.collegeboard.org,
  act.org). If a PDF will not open, try the HTML course page, then a second official
  page; use a non-official page only to locate facts, and mark any fact you could not
  confirm on an official page as "unconfirmed".
- Record the title, URL and effective date of each page you relied on.
- Do not copy official questions, passages or long runs of text into your report.
  Paraphrase; quote at most a few words (topic codes and unit names are fine).
- Do not trust your memory for what the specification says now. Specifications change:
  look it up, and say what changed if the app appears to follow an older version.

## What to judge

1. **Coverage**: for every official unit, domain or reporting category, which app skills
   cover it, and what is missing or thin (a topic with no questions; a topic covered by
   one template). Name the official topic code or name for each gap.
2. **Weighting**: compare the app's share of questions and its timed-test layout with
   the official weights, section structure, question counts and timing.
3. **Format and stimulus**: does the real exam ask in forms the app lacks or under-uses
   (question sets on one stimulus, sources, data, graphs, maps, images, experiments,
   code, passages of a given length, student-produced answers, calculator and
   no-calculator parts, number of answer options)? Use the counts in your pack.
4. **Skills versus recall**: the real exam's skills or practices (argument, data
   analysis, sourcing, modeling and so on). Does the app practice them, or mostly recall?
5. **Level and appropriateness**: are easy, medium and hard really different and is hard
   as hard as the real exam's harder questions? Anything outside the specification,
   out of date, wrong, misleading, unsuitable for a teenager, or not in American
   English? Are explanations good enough to learn from?
6. **Accuracy of what you read**: any question whose keyed answer is wrong or arguable,
   any second defensible option, any give-away pattern. Give the `question_id`.

Be concrete and fair. A gap needs evidence on both sides: what the specification says
(with where) and what the app has (with a skill name, a count or a question id). Do not
list something as missing until you have searched the content for it, for example:

    grep -rli "keyword" /home/claude/zany-test-prep/content/exams/<id>/ | head

Separate what you verified from what is your judgement. If the content is good in some
respect, say so in a line; the owner needs the true picture, not a long list.

## Rules

- Read-only: do not edit, create, move or delete anything in the repository, and run no
  git command that changes anything. Do not run the generators or the build tools.
- Write exactly one file, the report, at the path given in your task. Scratch files, if
  you need any, go in `/tmp/gaps/scratch/<id>/`.
- Do not start other agents. Do the work yourself.
- Keep going until the report is complete; do not stop to ask questions. If something
  blocks you, write down what and carry on with the rest.

## The report (Markdown, this exact outline, 700 to 1,400 words)

    # <Exam name> (`<id>`)

    **Specification read:** title, URL, effective date (one line each). What would not open.

    ## Verdict
    Two to four sentences: how complete, how appropriate, the one or two things that
    matter most.

    ## Coverage against the official outline
    A table: official unit or domain | official weight | app skills | app share of
    questions | judgement (good / thin / missing / over-weighted), one row per unit.

    ## Gaps
    One entry per gap, most important first, at most 12:
    ### G1. <short title>
    - Severity: High / Medium / Low
    - Kind: missing topic | thin topic | weighting | format | stimulus | skills |
      level | accuracy | appropriateness | out of date | other
    - Official: what the specification says, and where
    - App: what the app has (skill, counts, question ids)
    - Suggested work: what to build or change
    - Size: S (a day or less) / M (several days) / L (a week or more)

    ## Outside the specification, wrong or unsuitable
    Items with question ids, or "None found in what was read".

    ## Sample read
    How many questions and lessons you read beyond the pack, from which skills, and
    what you found: quality of wrong answers, tiers, explanations.

    ## Not checked
    What you did not or could not check, plainly.

Severity: **High** = a student who relied on the app would meet a substantial, scored
part of the exam unprepared, or would be taught something wrong. **Medium** = a real
difference from the exam that costs some marks or realism. **Low** = polish.

When the file is written, reply with at most 120 words: the verdict, the three most
important gaps with severity, and anything you could not check. Nothing else.
