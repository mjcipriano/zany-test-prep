# AP Human Geography (`aphug`)

**Specification read:**
- AP Human Geography Course and Exam Description (PDF), https://apcentral.collegeboard.org/media/pdf/ap-human-geography-course-and-exam-description.pdf, effective Fall 2020 (V.1), still the posted version.
- AP Human Geography course page, https://apcentral.collegeboard.org/courses/ap-human-geography, read 18 Dec 2026: unit and skill weights; no change notice.
- AP Human Geography Exam page, https://apcentral.collegeboard.org/courses/ap-human-geography/exam: exam 3 May 2027, digital in Bluebook; format stated as stable.
- Not opened: the CED "Clarifications and Corrections" document; the text of Topic 3.8.

## Verdict
The app is a clean, mostly accurate vocabulary trainer for 132 terms, and little more. Every text question (750 of 792) asks the student to match a term, its definition, or one of two fixed one-sentence scenes. The real section has 30–40% of questions on a stimulus and weights four skills other than concept recall at about two thirds; the app has 5% stimulus (maps only, Units 1 and 4) and no spatial-relationship or scale questions. No change for May 2027 was found; the content is not out of date, only far too narrow.

## Coverage against the official outline
| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Thinking Geographically | 8–10% | `hug_thinking` | 72 (9.1%) | Weight good; thin |
| 2 Population and Migration | 12–17% | `hug_population`, `hug_migration` | 144 (18.2%) | Thin; slightly over-weighted |
| 3 Cultural Patterns | 12–17% | `hug_culture`, `hug_language_religion` | 144 (18.2%) | Thin; slightly over-weighted |
| 4 Political Patterns | 12–17% | `hug_political`, `hug_governance` | 144 (18.2%) | Best unit (16 real maps); still thin |
| 5 Agriculture and Rural Land Use | 12–17% | `hug_agriculture` | 72 (9.1%) | Under-weighted and thin |
| 6 Cities and Urban Land Use | 12–17% | `hug_urban` | 72 (9.1%) | Under-weighted and thin |
| 7 Industry and Development | 12–17% | `hug_development`, `hug_industry` | 144 (18.2%) | Thin; slightly over-weighted |

Timed test: 60 questions in 60 minutes matches Section I; `exam.yaml` sets no unit weights, so a test follows the pool shares.

## Gaps

### G1. Almost no stimulus questions, and none outside Units 1 and 4
- Severity: High
- Kind: stimulus
- Official: about 30–40% of questions reference a stimulus, half quantitative and half qualitative, some in sets (Exam page).
- App: 42 of 792 (5.3%), about 3 per practice test against 18–24. All are maps; no table, graph, model diagram or set. Several need only the key (`aphug-hug-hug-governance-easy-b0004`).
- Suggested work: drawable without photographs, in order of value: population pyramids; demographic transition graph; tables of development indicators; urban models (including galactic, Latin American, Southeast Asian, African); von Thünen rings; bid-rent curves; rank-size charts; world-region choropleths; survey-pattern diagrams; district grids for gerrymandering. Two or three questions per stimulus. Photographs (cultural landscapes, land use, satellite images) stay a stated limit.
- Size: L

### G2. One skill of five is practiced
- Severity: High
- Kind: skills
- Official: Concepts and Processes 25–36%; Spatial Relationships 16–25%; Data Analysis, Source Analysis and Scale Analysis 13–20% each (course page).
- App: 172 definition questions, 490 "which term fits this scene", 88 two-scene pairs, 42 maps. Nothing asks for a likely outcome, a comparison of two places, the limits of a model, or the same pattern at two scales.
- Suggested work: new families: predict an effect in a described region; compare two countries from a table; the same data at national and local scale; limits of Rostow, von Thünen, Burgess, Malthus.
- Size: L

### G3. Large parts of the topic list have no questions
- Severity: High
- Kind: missing topic
- Official: CED topics 1.1–7.8.
- App: 12 terms per skill. Searched and absent: map projections, GIS, remote sensing, census, possibilism, scales of analysis (Unit 1); agricultural density, doubling time, epidemiological transition, Ravenstein, asylum seekers, women and aging (Unit 2); Buddhism, Sikhism, Judaism, hearths, Indo-European (Unit 3); geometric and consequent boundaries, Berlin Conference, redistricting, self-determination, United Nations (Unit 4); long lots, settlement patterns, hearths, Columbian Exchange, Second Agricultural Revolution, GMOs, food deserts, women in agriculture (Unit 5); megacities, world cities, exurbs, gravity model, galactic and regional city models, bid-rent, smart growth, squatter settlements, zoning (Unit 6); Industrial Revolution, quinary sector, break-of-bulk, GNI, IMF, export-processing zones, post-Fordism, growth poles, SDGs (Unit 7).
- Suggested work: roughly double the term tables, topic by topic.
- Size: L

### G4. Tiers do not differ and questions repeat
- Severity: Medium
- Kind: level
- Official: harder real questions reason from an unfamiliar scenario or source.
- App: 132 terms and 264 scene sentences produce all 750 text questions. Medium and hard reuse the same sentences (`aphug-hug-hug-thinking-medium-b0009`, `aphug-hug-hug-thinking-hard-b0012`). Wrong options are other terms' scenes, so a student soon answers from memory. Explanations restate the definition.
- Suggested work: near-miss scenes per term (other courses have them in `wrong_more_<course>.py`; this one does not), four or more scenes per term, explanations that contrast the nearest wrong option.
- Size: M

### G5. Units 5 and 6 under-weighted
- Severity: Medium
- Kind: weighting
- Official: 12–17% each.
- App: 9.1% each; four other units 18.2%.
- Suggested work: split each into two skills; add unit weights to the timed test.
- Size: M

### G6. Concepts are rarely applied to real places
- Severity: Medium
- Kind: skills
- Official: essential knowledge names real examples (devolution in Spain, Belgium, Canada, Nigeria).
- App: about 20 of 264 scenes name a real place (Egypt and the Nile, Japan, Iceland, the Kurds, Yugoslavia, Haiti, India). No question uses a real figure, so nothing is dated, and nothing trains real-world application.
- Suggested work: real-place sets with sourced data (UN, UNDP), the source year stored beside each figure.
- Size: M

### G7. Free response is absent
- Severity: Medium
- Kind: format
- Official: three questions, 75 minutes, 7 points each, 50% of the score; two carry stimuli.
- App: none (known limit).
- Suggested work: self-scored prompts with a 7-point checklist, or "which response earns the point" items.
- Size: M

### G8. Lessons teach 8 of 12 terms and no models
- Severity: Medium
- Kind: other
- App: a skill's three lessons are the same card. The last four terms of each table are tested but never taught (`hug_urban`: suburbanization, urban sprawl, redlining, edge city).
- Suggested work: one distinct lesson per tier; add model screens.
- Size: S

### G9. Keyed answers that are wrong or arguable
- Severity: Medium
- Kind: accuracy
- App: see next section.
- Suggested work: fix four items and add three overlap pairs.
- Size: S

## Outside the specification, wrong or unsuitable
- `aphug-hug-hug-population-hard-q08`: "about 2.1 is needed for a population to replace itself" is keyed to the definition of total fertility rate; the option "children per woman needed to keep a population the same size" fits better.
- `aphug-hug-hug-agriculture-medium-q04`: keyed shifting cultivation; "Extensive agriculture" is also right (CED 5.1 lists shifting cultivation as extensive).
- `aphug-hug-hug-agriculture-medium-q07`: keyed plantation agriculture; "Intensive agriculture" (CED 5.1) and "Agribusiness" also fit a foreign-owned tea estate.
- `hug_political`, "subsequent boundary": both scenes (borders drawn to separate two peoples) describe what textbooks call a consequent boundary, a CED term the app lacks.
- `aphug-hug-hug-thinking-hard-b0007`: distance by the Pythagorean theorem; not an exam task.
- `aphug-hug-hug-governance-easy-q04` and the lesson: Western Sahara is shaded as one of "all 55 states of Africa". That follows the AU's list, but its status is disputed and deserves a note.
- Nothing unsuitable for teenagers was found. Religion, ethnicity, migration and redlining are handled factually and neutrally. American English throughout.

## Sample read
Beyond the pack: all 42 map questions and about 100 text questions across the 11 skills and three tiers; 7 lessons; the full term, wrong-definition and membership tables in `hug_gen.py`, `wrong_concepts.py` and `map_figures.py`. Definitions are accurate. Wrong definitions are written per term and believable; wrong scenes are borrowed from other terms and easy to exclude. Answer positions are balanced. Membership lists (EU 27, NATO 32, ASEAN 11, AU 55, Arctic Council 8) agree with what I know.

## Not checked
- Membership lists were not re-verified online for December 2026.
- Figures were judged from `alt` text, not rendered.
- Timed-test sampling code was skimmed, not traced; map outlines for disputed areas (Crimea, Kosovo, Taiwan) were not inspected.
- About 650 text questions were not read one by one; they come from the 132-row tables, which I read in full.
