# Content model & pipeline

All practice content is **original, SAT-, ACT- and AP-style** material with **no
copyrighted College Board or ACT, Inc. questions**. Content is exam-agnostic by
design: the SAT, the ACT and the AP courses share the same schemas. An AP course is
one domain whose sections are its units and whose skills are the topics taught within
each unit; its `exam.yaml` sets `unit_headings: true` and `scoring.type: ap_5`.

## Where content lives

```text
content/
├── exams/
│   ├── sat/
│   │   ├── exam.yaml          # exam descriptor (id, names, domains, timed_test, scoring)
│   │   ├── skills.yaml        # skill map: domains → sections → skills → subskills
│   │   ├── lessons/{rw,math}/ # one JSON object per lesson
│   │   ├── questions/{rw,math}/        # one JSON file per lesson = an array of questions
│   │   ├── questions/bank/{rw,math}/   # practice-bank items (not bound to a lesson)
│   │   └── manifest.json      # lists every lesson + question file for the builder
│   └── act/                   # same layout; domains english/math/reading/science
├── reference/                 # reference sheets, read by the app as they are (see below)
├── schemas/
│   ├── question.schema.json   # JSON Schema (draft-07) for a question
│   ├── reference.schema.json  # JSON Schema (draft-07) for a reference sheet
│   └── lesson.schema.json     # JSON Schema (draft-07) for a lesson
├── prompts/                   # reusable AI content-generation prompts
└── validators/README.md       # what the validator checks
```

The canonical content under `content/exams/<exam>/` is the **source of truth**. The
app never loads it directly; instead `tools/build_bundle.py` compiles each exam into
`assets/content/<exam>.bundle.json` and `<exam>.bank.json` and writes
`assets/content/exams.json` (the list of shipped exams with display names), which the app
loads at runtime.

See the README for the current lesson/question counts per exam.

## The exam descriptor — `exam.yaml`

```yaml
exam_id: sat
exam_name: "SAT"
display_name: "Digital SAT"
tagline: "Reading, Writing & Math"   # shown in the exam picker
enabled: true            # only enabled exams are surfaced in the UI / bundle list
content_version: "2.1.0"  # bumped whenever content changes; build_bundle.py enforces it
domains: [reading_writing, math]
difficulties: [easy, medium, hard]
question_types: [multiple_choice, student_produced, passage_reading,
                 grammar_editing, data_interpretation, multi_step_math]
# Full-length practice test layout (app: Practice Test).
timed_test:
  intro: "This mirrors the Digital SAT: ..."
  modules:
    - { name: "Reading & Writing — Module 1", domain: reading_writing, count: 27, minutes: 32,
        shares: { craft_and_structure: 28, information_and_ideas: 26,
                  standard_english_conventions: 26, expression_of_ideas: 20 } }
    # ...
    # shares (optional): the official weight of each section of the module's domain. The
    # module is dealt in these proportions whatever the bank holds; a short section is
    # made up from the others. AP courses take theirs from UNIT_WEIGHTS in ap_exams.py.
    # sets (optional): how passage sets are dealt into a linear module. With shares, each
    # next set is the one that best makes up what the sections are still short of.
    # quotas (optional), e.g. [ { tag: reasoning, count: 12 } ]: in a linear module, how
    # many tagged single questions it holds. On an adaptive plan, the most tagged
    # questions the harder second module takes among its hard ones; everywhere else in
    # that domain a tagged question is dealt only when its section has no other left.
    # typed (optional), e.g. { algebra: 2, advanced_math: 1 }: on an adaptive plan, how many
    # of each share's questions are typed (student_produced); the rest have options. The
    # keys are keys of shares. Which difficulty they fall on is left to chance.
    # order (optional), a list of sections or skills: on an adaptive plan, the questions are
    # shown in that order, each part from easy to hard. Without it the whole module runs
    # from easy to hard.
# Score scale: sat_1600 (200-800 per section, summed), act_36 (1-36 per
# section, composite = rounded mean of composite_domains) or percent.
scoring:
  type: sat_1600
  composite_label: "Estimated total score"
```

The ACT descriptor uses four domains (`english`, `math`, `reading`, `science`), one
timed module per section (50/45/36/40 questions in 35/50/40/40 minutes) and
`scoring: {type: act_36, composite_domains: [english, math, reading]}` — Science is
scored but, as on the enhanced ACT, not part of the composite.

## The skill map — `skills.yaml`

A nested tree of `exam → domains → sections → skills → subskills`. Skill ids are
stable identifiers referenced by lessons and questions; the validator checks that
every `domain`/`section`/`skill`/`subskill` used by content exists here.

```yaml
domains:
  - id: reading_writing
    name: "Reading and Writing"
    sections:
      - id: information_and_ideas
        name: "Information and Ideas"
        skills:
          - id: main_idea
            name: "Central Ideas and Main Idea"
            subskills: [central_idea, summary]
          # …
  - id: math
    sections:
      - id: algebra
        skills:
          - id: linear_equations
            subskills: [one_variable, two_variable, slope_intercept]
          # …
```

The SAT map covers Reading & Writing (Information and Ideas, Craft and Structure,
Expression of Ideas, Standard English Conventions) and Math (Algebra, Advanced
Math, Problem-Solving and Data Analysis, Geometry and Trigonometry).

## Question schema

Defined in `content/schemas/question.schema.json` (draft-07,
`additionalProperties: false`). The matching app model is `Question` in
`lib/domain/models/question.dart`.

### Required fields

| Field | Type | Notes |
| --- | --- | --- |
| `question_id` | string | Unique, pattern `^[a-z0-9]+(?:-[a-z0-9]+)*$`. Convention: `sat-<domain>-<skill>-<n>-qNN`. |
| `exam_id` | string | e.g. `"sat"`. |
| `exam_name` | string | e.g. `"SAT"`. |
| `domain` | string | Must exist in `skills.yaml`. |
| `section` | string | Must exist in `skills.yaml`. |
| `skill` | string | Must exist in `skills.yaml`. |
| `lesson_id` | string | The owning lesson; must exist. |
| `difficulty` | enum | `easy` \| `medium` \| `hard`. |
| `question_type` | enum | One of the six types below. |
| `estimated_time_seconds` | integer | 10–600. |
| `prompt` | string | The question text (min length 5). |
| `explanation` | string | Why the answer is correct (min length 10). |
| `version` | string | Semver, e.g. `"1.0.0"`. |
| `tags` | string[] | At least one tag. Generated items also carry `family:<name>` (the question form that produced them; used by the validator's variety check) and, for ACT English, `act-no-change`. |

### Optional fields

| Field | Type | Notes |
| --- | --- | --- |
| `subskill` | string | Should exist in `skills.yaml` when present. |
| `stimulus` | object | Passage or table shown above the prompt (see below). |
| `choices` | object[] | 2–6 answer choices (required for MC-style types). SAT items use 4 (`A`–`D`); ACT Math items use 5 (`A`–`E`). |
| `correct_choice` | string | The id (`A`–`F`) of the correct choice (required for MC-style types). |
| `answer` | object | Numeric/string answer (required for `student_produced`). |
| `answer_verification` | string | A machine-checkable note, e.g. `"4*11+9=53"`. |

### Conditional rule

The schema enforces:

- `question_type == student_produced` → the `answer` object is **required**.
- any other type → `choices` **and** `correct_choice` are **required**.

### The `choices` array

Each choice is `{ "id": "A".."F", "text": "...", "rationale": "..." }`. The
`rationale` explains why a wrong choice is wrong (the correct choice's rationale
is typically `"Correct."`). Every choice must have a non-empty rationale.

### The `stimulus` object

```jsonc
{
  "type": "passage" | "table" | "paired_passages" | "figure" | "image" | "code" | "set",
  "title": "optional title",
  "text": "passage text",          // primary passage / table intro
  "text_b": "second passage",      // only for paired_passages
  "table": {                        // only for table stimuli
    "caption": "optional",
    "headers": ["Year", "Sales"],
    "rows": [["2019", "120"], ["2020", "98"]]
  },
  "figure": { "kind": "graph", "alt": "..." },  // only for figure stimuli; see Figures below
  "image": { "id": "apush-...", "alt": "...", "credit": "..." },  // only for image stimuli; see Picture sources
  "parts": [ { "type": "passage", ... }, { "type": "table", ... } ]   // only for set stimuli
}
```

A `set` stimulus is several pieces under one title, shown one under another: an
introduction (a `passage` part with its own title), then `table`, `figure` or `image` parts. ACT
Science passage sets use it (`tools/content_gen/act_science_sets.py`). Every question of
a set carries the same stimulus and a `passage-set:<id>` tag.

#### Picture sources

A cartoon, poster, photograph or old map is an `image` stimulus (AP history courses; build
it with `history_sets.image`). The app shows it at the width of the card with its `title`
above and its `credit` below; a tap opens it full screen with pinch zoom.

- File: `assets/images/sources/<id>.webp`, 320 to 900 px wide, at most 90 KB, at most twice
  as tall as wide. The id is `<exam>-<slug>`.
- Ledger: one entry in `content/images/<exam>.json` with `id`, `title`, `creator`, `date`,
  `source_url`, `rights` (the holder's own words), `rights_url`, `checked` (the day the page
  was read), `width`, `height`. The app shows the ledger under About, Sources and credits;
  the screen's other entries (maps, texts, fonts, sounds) are in `content/credits.json`.
- Only items the holder marks as public domain or "no known restrictions", published before
  1931 or made by the U.S. government.
- `alt` says everything that is seen and every word that can be read, at least 25 words, and
  nothing about what it means. It is the screen reader's text and stands in for a missing file.

`tools/dev/add_image.py URL ID` downloads a picture from the Library of Congress or Wikimedia
Commons, crops and scales it, and writes the file and the entry. The validator
(`tools/content_gen/source_images.py`) checks the limits, that every entry is complete, that
every picture shown has an entry and that every entry is shown.

#### Maps of the past

`tools/content_gen/history_maps.py` draws eight maps for the history sets (Europe about 1550, after
1648, in 1815, 1914 and 1955; Eurasia about 1700; the Mongol khanates about 1300; Africa in 1914) with
the letters, names and shading a question needs, and writes their `alt`. The outlines are in
`tools/content_gen/data/history_outlines.json`, made by `tools/make_history_outlines.py` from
Cliopatria (CC BY 4.0, credited in the app) and Natural Earth. `docs/fact-checks/v320-images.md`
says what was checked and which borders no question may turn on. After a change run
`python3 tools/audit/history_maps.py` and look at the previews.

### The `answer` object (student-produced / grid-in)

```jsonc
{
  "type": "numeric" | "string",
  "value": 11,                 // canonical value (number or string)
  "accepted": ["11"],          // accepted textual forms (>= 1)
  "tolerance": 0.0,            // numeric tolerance for "close enough"
  "mistakes": [                // optional: common wrong answers, each with a note
    { "value": 27, "note": "You forgot the factor of ½." }
  ]
}
```

A question with several right answers ("What is one solution ...") lists every one of them
in `accepted`, has the first as its `value`, and carries the tag `several-answers`. A typed
question in the SAT suite has at least one exact form that fits the answer field: five
characters, or six with a minus sign (`util.fits_field`). When a student types a value from
`mistakes`, the lesson shows its note.

The offline grader (`AnswerChecker` in `lib/domain/services/answer_checker.dart`)
accepts an input if it exactly matches any `accepted` string, or, for numeric answers,
if it equals `value` or any accepted number (within `tolerance`, or `1e-6`). It reads whole
numbers, decimals and fractions like `3/4`, and it takes a decimal rounded or cut off to
fill the field (`0.666`, `.6667` for 2/3; not `0.67`). A `$`, a `%` and commas between
thousands are ignored, with a note that the test does not take them. A mixed number
(`3 1/2`) or an entry with units is not graded: the field says how to type it.

### Example question (multiple choice)

```jsonc
{
  "question_id": "sat-math-area-volume-1-q01",
  "exam_id": "sat", "exam_name": "SAT",
  "domain": "math", "section": "geometry_trigonometry", "skill": "area_volume",
  "subskill": "area",
  "lesson_id": "sat-math-area-volume-1",
  "difficulty": "easy", "question_type": "multiple_choice",
  "estimated_time_seconds": 70,
  "prompt": "A triangle has a base of 3 and a height of 9. What is its area?",
  "choices": [
    { "id": "A", "text": "27",   "rationale": "You forgot the factor of ½." },
    { "id": "B", "text": "12",   "rationale": "This adds the dimensions instead of using the area formula." },
    { "id": "C", "text": "6",    "rationale": "Average of the sides is not the area." },
    { "id": "D", "text": "27/2", "rationale": "Correct." }
  ],
  "correct_choice": "D",
  "explanation": "Area of a triangle = ½ × base × height = ½×3×9 = 27/2.",
  "version": "1.0.0",
  "tags": ["geometry", "area"]
}
```

### Example question (student-produced / grid-in)

```jsonc
{
  "question_id": "sat-math-linear-equations-1-q04",
  "exam_id": "sat", "exam_name": "SAT",
  "domain": "math", "section": "algebra", "skill": "linear_equations",
  "subskill": "one_variable",
  "lesson_id": "sat-math-linear-equations-1",
  "difficulty": "easy", "question_type": "student_produced",
  "estimated_time_seconds": 70,
  "prompt": "If 4x + 9 = 53, what is the value of x?",
  "answer": { "type": "numeric", "value": 11, "accepted": ["11"], "tolerance": 0.0 },
  "explanation": "Subtract 9 from both sides: 4x = 44. Divide by 4: x = 11.",
  "answer_verification": "4*11+9=53",
  "version": "1.0.0",
  "tags": ["algebra", "linear", "grid-in"]
}
```

## Figures

A question shows a figure with `"stimulus": {"type": "figure", "figure": {...}}`. The
figure is a declarative spec, `{"kind": ..., ...}`, drawn by
`lib/features/lessons/figure_view.dart`. Build figures with
`tools/content_gen/figures.py` (one function for each type of figure, each writing the
`alt` description from the same data) and wrap the result with `figures.stimulus(fig)`.
`tools/validate_content.py` runs `figures.validate` on every figure in the bank: an
unknown kind, a graph or diagram without `alt`, a point outside the axes or the canvas,
and a malformed part are errors. `tools/make_figures_demo.py` builds one of everything
into `test/fixtures/figures_demo.json`, which the Flutter tests and the screenshot
previews (`test/screenshots/figures_preview_test.dart`) draw.

Every figure may carry `caption` (bold text above it) and `alt` (the screen-reader
description, required for `graph` and `diagram`).

| `kind` | What it draws |
| --- | --- |
| `right_triangle`, `rect`, `circle`, `box`, `cylinder` | A labelled geometry figure: `labels` (`a`, `b`, `c`, `w`, `h`, `l`, `r`, `d`), `angle`, `sector`. |
| `scatter` | Unnumbered scatterplot: `points` (`[x, y]` pairs), `line` (`m`, `b`), `xlabel`. Kept for released content; new scatterplots use `graph`. |
| `graph` | Numbered axes with lines, curves, points, shaded regions, a histogram, a bar chart, a dot plot or box plots. |
| `diagram` | Shapes, arrows, text and standard symbols on a logical canvas. |

### `graph`

Released content uses the first block of keys below, and they keep their meaning.

| Key | Meaning |
| --- | --- |
| `x_label`, `y_label` | Axis titles. |
| `x_min`, `x_max`, `y_min`, `y_max` | Axis ranges (`*_min` defaults to 0). A range may be negative; the axis lines are drawn through zero when zero is inside the range. |
| `x_ticks`, `y_ticks` | Where the grid lines and tick labels go: numbers, or `{"value": 1.5708, "label": "π/2"}` for a tick with its own text. |
| `lines[]` | `label`, `points` (`[x, y]` pairs), `dashed`, `label_at` (`"start"`, `"end"`, `"none"` or `[x, y]`). |
| `points[]` | `x`, `y`, `label`. |
| `guides[]` | `x`, `y`: dashed drops from a point to both axes. |
| `hlines[]`, `vlines[]` | `y` (or `x`) and `label`: a dashed reference line. |
| `lines[].curve` | `true` draws a smooth curve through the points that never swings past them (a monotone cubic). A line given as many sample points needs no flag. |
| `lines[].segments` | Instead of `points`: a list of point lists, for a line with gaps (1/x, a piecewise function). |
| `lines[].style` | `"dashed"`, `"dotted"`, `"dashdot"`, `"long"`. |
| `lines[].arrows` | `"start"`, `"end"` or `"both"`: arrowheads at the ends. |
| `lines[].markers` | `true`, or `"circle"`, `"square"`, `"triangle"`, `"diamond"`: a marker at each given point. |
| `lines[].color` | A palette slot (below) instead of the next series colour. |
| `points[].open` | `true` for an open circle (a value that is not included). |
| `points[].label_pos` | `"n"`, `"ne"`, `"e"`, `"se"`, `"s"`, `"sw"`, `"w"`, `"nw"`; left out, the label goes where it is clear of lines and other labels. |
| `regions[]` | A shaded area: `{"kind": "under", "line": "D", "from": 0, "to": 40, "base": 0}`, `{"kind": "between", "lines": ["f", "g"], "from": 0, "to": 6}` or `{"kind": "polygon", "points": [...]}`; each takes `label`, `label_at`, `color`, `hatch`. |
| `notes[]` | `x`, `y`, `text`: words written on the plot. |
| `legend` | `true` names the lines in a legend under the graph (each with its own dash pattern) instead of at their ends. |
| `grid` | `false` hides the grid lines. |
| `histogram` | `{"edges": [...], "counts": [...]}` on the numeric axes: touching bars. |
| `bars` | `{"categories": [...], "series": [{"label", "values"}], "show_values"}`: a bar chart on a category axis (no `x_*` keys). Two to four series are drawn side by side, each with its own fill pattern, and get a legend. |
| `dots` | `{"values": [[value, count], ...]}`: a dot plot above a number line (no `y_*` keys). |
| `boxes[]` | `label`, `min`, `q1`, `median`, `q3`, `max`, `outliers`: box plots, one under another on a shared axis (no `y_*` keys). |

A figure shows one of `bars`, `dots`, `boxes` or the line-and-point graph (which may
also carry a `histogram`).

### `diagram`

`{"kind": "diagram", "width": 300, "height": 180, "elements": [...], "alt": "..."}`. The
canvas is `width` by `height` logical units and is scaled to the card; with `width`
300, a unit is about one pixel on a phone. Positions and sizes are in units; text sizes
and line widths are in pixels, so text is the same size on every figure. Elements are
drawn in order. Angles are in degrees, counter-clockwise from "to the right" (90 is up).

| `type` | Keys |
| --- | --- |
| `rect` | `x`, `y`, `w`, `h`, `r` (corner radius), `label` |
| `circle`, `ellipse` | `cx`, `cy`, `r` (or `rx`, `ry`), `label` |
| `polygon` | `points`, `label`, `label_at`, `label_width` |
| `line` | `from`, `to` |
| `polyline` | `points`, `smooth` |
| `arrow` | `from`, `to`, `bend` (a curved arrow), `via` (an elbowed arrow), `heads` (`end`, `start`, `both`, `none`), `label`, `label_t`, `label_offset` |
| `arc` | `cx`, `cy`, `r`, `start`, `sweep`, `label`, `heads` |
| `wedge` | `cx`, `cy`, `r`, `r_inner`, `start`, `sweep`, `label`, `label_r` |
| `text` | `x`, `y`, `text`, `anchor` (`start`, `middle`, `end`), `max_width`, `halo` |
| `band` | `y`, `h`, `x`, `w`, `label`, `note`: a level layer |
| `dots` | `points`, `r`, `hollow`, `shape` (`square`): particles |
| `resistor`, `battery`, `capacitor`, `switch`, `bulb`, `ammeter`, `voltmeter` | `from`, `to` (the symbol is drawn half-way, with wire to both ends), `label`, `label_side`, `closed` (switch). A battery's `to` end is its positive terminal. |
| `force` | `from`, and `to` or `angle` and `length`; `label` is written past the arrowhead |
| `male`, `female` | `x`, `y`, `size`, `filled` (affected), `half` (carrier), `label`: pedigree symbols |

Shapes and lines also take `fill`, `stroke`, `solid` (a full fill, not a tint), `hatch` (stripes over the tint), `dashed`,
`line_width`, and labels take `size` (`xs`, `s`, `m`, `l`), `weight` (`normal`) and
`color`. Colours are never hex values. They are palette slots, mapped to the light and
the dark theme by the app: `ink`, `accent`, `amber`, `teal`, `rose`, `muted`, `surface`
(and `none`). Graph series take the slots in that order.

Text is drawn in the app's font, as question text is. In the headless tests and
screenshot previews that font has Greek letters, °, −, ½ and Ω but not subscript
digits or arrow characters, which show there as empty boxes (a phone supplies them
from its own fonts). A label that has to be checked in a preview avoids them.

## The six question types

| `question_type` | Answer style | Typical content |
| --- | --- | --- |
| `multiple_choice` | one correct `choice` | standard 4-option items (math or RW) |
| `student_produced` | `answer` object (grid-in) | numeric free-response math |
| `passage_reading` | one correct `choice` over a `passage`/`paired_passages` stimulus | reading comprehension, inference, evidence |
| `grammar_editing` | one correct `choice` | Standard English conventions, transitions, concision |
| `data_interpretation` | one correct `choice` over a `table` stimulus | data analysis / statistics |
| `multi_step_math` | one correct `choice` | word problems needing several steps |

All five MC-style types require exactly one `correct_choice`; only
`student_produced` uses the `answer` object. In the app, `QuestionType`
(`lib/domain/models/question.dart`) maps these strings to the renderer.

## Lesson schema

Defined in `content/schemas/lesson.schema.json`. The app model is `Lesson` in
`lib/domain/models/lesson.dart`.

| Field | Type | Notes |
| --- | --- | --- |
| `lesson_id` | string | Unique, hyphen-slug. Convention: `sat-<domain>-<skill>-<n>`. |
| `exam_id` / `exam_name` | string | `"sat"` / `"SAT"`. |
| `domain` / `section` / `skill` | string | Must exist in `skills.yaml`. |
| `title` | string | Short human title (min 3). |
| `subtitle` | string | Optional one-liner. |
| `order` | integer | ≥ 0; orders lessons within the path. |
| `difficulty` | enum | Overall lesson level. |
| `estimated_minutes` | integer | 3–30. |
| `teaching_card` | object | `{ title, body, key_points[≥2], worked_example? }`. |
| `question_ids` | string[] | 8–25 ids, in learner order; each must resolve to a real question. |
| `prerequisite_lesson_ids` | string[] | May be empty; each must reference an existing lesson. |
| `unlock_xp` | integer | ≥ 0; total XP required to unlock (`0` for first-in-path). |
| `tags` | string[] | ≥ 1. |
| `version` | string | Semver. |

The `teaching_card` is the short concept explainer shown before the questions.
`prerequisite_lesson_ids` + `unlock_xp` drive the unlock logic (see
[gamification.md](gamification.md)).

## Free-response tasks

An exam may have `content/exams/<id>/free_response.json`, a list of tasks that
`tools/build_bundle.py` copies into the bundle under the optional key `free_response`.
The app shows them under **Free response** (home screen); an exam without the key has no
such entry. The tasks are written in `tools/content_gen/frq_<group>.py`; the docstring of
`tools/content_gen/free_response.py` is the contract and its `problems()` the check.

| Field | Meaning |
| --- | --- |
| `id` | Unique within the exam. Scores and drafts are stored under it, so never reuse one. |
| `kind` | The exam's own name for the task type. The list groups tasks by it, in the order kinds first appear. |
| `title`, `minutes`, `skill` | Title, suggested time (the clock never stops the student), skill id. |
| `calculator` | Optional `true`/`false`: shows "Calculator" or "No calculator". |
| `directions` | Optional text above the sources. |
| `stimulus` | Optional; any stimulus above. A `set` of more than three parts is shown as a list of titles that open in place, so give each part a `title` ("Document 3: ..."). |
| `parts[]` | `label`, `prompt`, `rubric`, `answer`. One part means an essay: its label is not shown. |
| `parts[].answer_stimulus` | Optional; any stimulus, shown under the model answer when it is opened (a correctly labeled graph, a program). |
| `parts[].rubric[]` | `points` and `text`. A row is one checkbox, all or nothing: split what can be earned separately. |
| `tips` | Optional common mistakes, shown with the scoring guide. |

The student marks their own work; the app adds up the ticked rows and never judges the
writing. Text is plain: line breaks are kept, Markdown is not interpreted.

## Reference sheets

`content/reference/` holds what the real exams give students on test day, in our own layout:
`index.json` says for every exam whether it gives a sheet and which file the app shows for it, and
each other file is one sheet (the SAT and both PSATs share one). They are written by
`tools/make_reference.py` from `tools/content_gen/reference_sheets.py`; edit that, not the JSON.
`pubspec.yaml` lists the folder, so there is no copy in `assets/`.

A sheet has `title`, `about` (one paragraph on where it comes from) and `sections`; a section has
`id`, `title`, optional `intro`, `sources` (URLs), `verified`, and `items`:

| `type` | Holds |
| --- | --- |
| `formula` | `label`, `lines` (each `math`, with an optional `name` and an optional `say` for screen readers), `note` |
| `shape` | the same with a drawing: `shape` is a key of `ShapeDrawing.descriptions` |
| `fact` | `text` |
| `symbols` | `rows` of `[symbol, meaning]` |
| `table` | `headers` (up to four), `rows`, `caption`, `note`; with `typed`, the last column is what to type on a keyboard and is shown as it is |
| `grid` | a large table with headings that stay in view: `corner`, `columns`, `rows` (`h`, `v`), optional `second` line of headings. Alone in its section |
| `code` | `label`, `code`, `text` |
| `elements` | the 118 elements |

`math`, labels and cells may use a small markup: `x_1`, `x^{ab}`, `\frac{a}{b}`, `\sqrt{a}`,
`\paren{a}`, `\bar{x}`, `\hat{p}`, `\vec{F}`, `\choose{n}{x}`, `\propto`.

`verified` is true only when every row was read against the exam owner's own page.
`tools/tests/test_reference_sheets.py` fails on anything unverified once its switch
`ALLOW_UNVERIFIED` is `False`, which it must be for a release. In `index.json`, `note` is what the
student reads on the practice test's first page when the exam gives no sheet. The sheets change:
compare them with College Board's page every fall (`docs/fact-checks/v320-refsheets.md` has the
editions).

## The pipeline: generate → validate → bundle

Three Python tools live under `tools/`. Run them inside the activated env
(`source scripts/activate.sh`).

### 1. Generate — `tools/generate_content.py`

Regenerates every exam's bank into `content/exams/<exam>/` by walking the exam's
plan (`tools/content_gen/exam_plans.py`) over the question **families** registered
by the generator modules in `tools/content_gen/` (see
[content-authoring.md](content-authoring.md) for the family contract). Each plan
has a fixed seed so output is **reproducible**. Math and science answers are
computed; conventions are rule-based; reading items draw from an authored
original-passage pool. It also writes each exam's `manifest.json`.

```bash
python tools/generate_content.py              # all exams
python tools/generate_content.py --exam act   # one exam
```

> You usually only run this when changing the generators themselves. Hand-authored
> edits to individual JSON files are fine too — just keep them schema-valid.

### 2. Validate — `tools/validate_content.py`

Validates everything under `content/exams/sat/` against the schemas and skill
map. Exit code `0` means clean. **This runs in CI on every push and PR.** It
checks (see `content/validators/README.md` for the full list):

- JSON Schema conformance for every question and lesson (unknown fields fail).
- Unique `question_id` and `lesson_id`; duplicate question ids reported explicitly.
- Referential integrity: lesson `question_ids` resolve; each question's
  `lesson_id` exists; `domain`/`section`/`skill`/`subskill` exist in `skills.yaml`;
  `prerequisite_lesson_ids` exist.
- Exactly one valid `correct_choice` for MC-style types.
- `student_produced` items have an `answer` whose accepted numeric forms parse.
- No placeholder text (`TODO`, `TBD`, `FIXME`, `lorem`, `xxx`, etc.).
- `version` present and valid for questions, lessons, and the exam.

```bash
python tools/validate_content.py              # every exam
python tools/validate_content.py --exam act   # one exam
```

It also enforces per-lesson **variety** (≥ 3 question families per generated lesson,
none above 50%) and cross-checks `exam.yaml`'s domains and timed-test modules against
`skills.yaml`.

### 3. Bundle — `tools/build_bundle.py`

Reads the manifest + lessons + questions + `exam.yaml` + `skills.yaml` and writes
two minified JSON files per exam to `assets/content/` (below),
plus `exams.json` describing the enabled exams (`id`, `name`,
`display_name`, `tagline`). Lessons are sorted by the exam's domain order (as
listed in `skills.yaml`), then by `order`, so the app's path is stable.

```bash
python tools/build_bundle.py
```

- `<exam>.bundle.json`: `{ schema_version, exam, skills, lessons[], questions[],
  free_response[], bank }`. The questions are those of the lessons, and `bank` is how many
  more there are. Home and the lessons need nothing else (SAT: 3 MB).
- `<exam>.bank.json`: `{ schema_version, exam_id, content_fingerprint, questions[] }`, the
  practice bank (SAT: 36 MB), which the app loads in the background afterwards.

Tools and tests read an exam with `exam_files.load(exam)` (`tools/exam_files.py`), which
puts the two together again and refuses files that are not from the same build. The
version and the fingerprint are those of the whole exam. **CI rebuilds the files and
fails if the committed `assets/content/` is stale**, so always run this and
commit the result after content changes.

## Content-generation prompts

`content/prompts/` holds reusable, explicit prompts so future AI agents can
extend the bank safely and consistently. Each one specifies strict output rules
(original content only, schema-exact, one correct answer, wrong-answer
rationales, accurate difficulty, estimated time, skill metadata, answer
verification).

| Prompt file | Use |
| --- | --- |
| `generate_sat_lesson.md` | Create one new SAT lesson object. |
| `generate_sat_math_questions.md` | Generate a set of SAT Math questions. |
| `generate_sat_rw_questions.md` | Generate a set of SAT Reading/Writing questions. |
| `expand_question_bank.md` | Expand an existing skill area with more items. |
| `review_question_quality.md` | Audit generated questions for quality/ambiguity. |
| `verify_math_questions.md` | Check math answer correctness. |
| `verify_rw_questions.md` | Check grammar/reading question correctness. |
| `convert_to_schema.md` | Convert drafted content into schema-exact JSON/YAML. |
| `generate_act_math_questions.md` | ACT Math (4 choices since the 2025 enhancements, no grid-ins, ACT skill map). |
| `generate_act_english_questions.md` | ACT English in the bracketed-portion / NO CHANGE format. |
| `generate_act_science_questions.md` | ACT Science (data, research summaries, conflicting viewpoints). |

See [content-authoring.md](content-authoring.md) for the end-to-end authoring
workflow.
