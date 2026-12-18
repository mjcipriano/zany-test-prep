# AP World History: Modern (`apworld`)

**Specification read:**
- *AP World History: Modern Course and Exam Description*, V.1, "Effective Fall 2026": https://apcentral.collegeboard.org/media/pdf/ap-world-history-modern-course-and-exam-description.pdf
- *AP World History: Modern Exam* page (exam on 6 May 2027): https://apcentral.collegeboard.org/courses/ap-world-history/exam
- *AP History Exam Updates*, effective with the May 2027 exam: https://apcentral.collegeboard.org/courses/ap-history-exam-updates
- Not opened: the CED Clarifications PDF. The CED was read as extracted text, so the maps and images in its sample questions were not seen.

## Verdict
The app is a sound, even-handed fact drill on 148 named developments across all nine units, and I found no wrong date in its table. It is not yet practice for the real multiple-choice section: every real question sits in a set on a source, while 96% of the app's questions have no source and 41% ask only for the order of dates. Europe supplies about a third of the developments, and South and Southeast Asia, Oceania and most of Unit 9 are thin.

## Coverage against the official outline
App share is of 1,048 questions.

| Official unit | Weight | App skills | App share | Judgement |
|---|---|---|---|---|
| 1 Global Tapestry, c. 1200–1450 | 8–10% | `wh_tapestry` | 6.0% | Thin: 1.2, 1.3, 1.5, 1.6 |
| 2 Networks of Exchange | 8–10% | `wh_exchange` | 6.9% | Thin: 2.1, 2.6 |
| 3 Land-Based Empires, c. 1450–1750 | 12–15% | `wh_empires`, `wh_belief` | 13.7% | Good on weight |
| 4 Transoceanic Interconnections | 12–15% | `wh_exploration`, `wh_colonial` | 11.5% | Slightly under; 4.6, 4.7 thin |
| 5 Revolutions, c. 1750–1900 | 12–15% | `wh_revolutions`, `wh_industrial` | 13.7% | Good on weight; Europe-heavy |
| 6 Consequences of Industrialization | 12–15% | `wh_imperialism`, `wh_responses` | 13.7% | Good; best regional spread |
| 7 Global Conflict, c. 1900–present | 8–10% | `wh_wwi`, `wh_wwii` | 13.7% | Over-weighted |
| 8 Cold War and Decolonization | 8–10% | `wh_coldwar`, `wh_decolonization` | 13.7% | Over-weighted; 8.7 missing |
| 9 Globalization | 8–10% | `wh_globalization` | 6.9% | Thin: 10 developments for nine topics |

## Gaps

### G1. No stimulus sets, primary sources, images, maps or data
- Severity: High
- Kind: format / stimulus
- Official: 55 questions in 55 minutes, in sets of three or four on one or more stimuli: primary and secondary texts, images, charts and maps, with at least one paired-text set (CED Exam Overview). Unchanged for May 2027.
- App: 45 questions (4.3%) carry a passage. There are 15 passages, one per skill, of 55 to 115 words, all labeled as a historian's interpretation written for the app. Each has three questions, split across the easy, medium and hard files, so they are never met as a set. No primary source, image, map, chart or paired source exists.
- Suggested work: build sets of three or four kept together. Use attributed public-domain primary excerpts (travel accounts, edicts, letters, treaties in pre-1930 translations), drawn charts (population, silver, slave voyages, industrial output, migration) and `map_figures.py` route maps on present-day coastlines (Silk Roads, Indian Ocean, trans-Saharan, Atlantic).
- Size: L

### G2. Recall and date order instead of historical thinking skills
- Severity: High
- Kind: skills
- Official: multiple choice assesses skills 1 to 5 (developments, sourcing and situation, claims and evidence, contextualization, making connections by comparison, causation, continuity and change). The CED gives no percentage per skill.
- App: chronology 432 (41%), identification 277 (26%), causation 294 (28%, one stored cause or effect per development), source analysis 45 (4%). No sourcing, comparison or continuity-and-change question exists. Chronology gives long processes one year (Akbar's reign 1556, Taiping 1850), and sets such as `apworld-wh-wh-exchange-medium-b0003` hold both Mansa Musa's pilgrimage (1324) and Ibn Battuta's travels (1325).
- Suggested work: cut chronology below 10%; write sourcing, comparison and continuity-and-change items on the G1 sources.
- Size: L, with G1

### G3. Free response not trained (60% of the score)
- Severity: High (known limit)
- Kind: format
- Official: three required short answers 20%, document-based question 25%, long essay 15%. From May 2027 all three short answers and the single long essay are required and the document question draws on 1200–2001.
- App: none; the timed-test intro says so accurately.
- Suggested work: multiple-choice items on choosing a thesis and using a document as evidence; self-scored short-answer prompts with model answers.
- Size: M

### G4. Regional balance leans to Europe
- Severity: Medium
- Kind: weighting
- Official: the CED's Geographical Coverage section asks for balanced coverage with no single region at the center.
- App: my tally of the 148 developments behind every question: Europe 46 (31%), East Asia 22, Americas 20, trans-regional 18, Africa 16, Middle East and Islamic world 15, South and Southeast Asia 10 (Southeast Asia 1), Oceania 1. Europe is 7 of 10 in `wh_revolutions` and in `wh_industrial`.
- Suggested work: add non-European developments (G5 to G7).
- Size: M

### G5. Units 1 and 2: topics missing
- Severity: Medium
- Kind: missing topic
- Official: 1.2 Dar al-Islam, 1.3 South and Southeast Asia, 1.5 Africa, 1.6 Europe, 2.1 Silk Roads, 2.6 environmental consequences, 1.7 and 2.7 comparison.
- App: searches found no Bhakti, Hausa, caravanserai or bills of exchange, and one file naming any of Vijayanagara, Khmer, Srivijaya or Majapahit. Ethiopia appears only for Adwa. Europe is one development (feudalism). The Silk Roads have no development of their own.
- Suggested work: about 10 new developments and a second skill in each unit.
- Size: M

### G6. Units 8 and 9: topics missing
- Severity: Medium
- Kind: missing topic
- Official: 8.6, 8.7, 9.2 disease, 9.3 environment, 9.5 reform, 9.6 culture, 9.7 resistance; also 7.4 and Cambodia in 7.8.
- App: zero hits for suffrage or feminism, Pinochet, Franco, Al-Qaeda, Nyerere, IMF or World Bank, New Deal, Negritude, and any globalized-culture example. Disease appears only as quinine and malaria in a passage, Gandhi in one file, Cambodia in none. Environment is the Kyoto Protocol alone.
- Suggested work: split Unit 9 into two skills; add about 15 developments.
- Size: M

### G7. Units 4 to 6: thin topics
- Severity: Medium
- Kind: thin topic
- Official: 4.4 African states, 4.6 challenges to state power, 4.7 social hierarchies, 5.4, 5.6, 5.7, 5.9, 6.2, 6.3.
- App: zero hits for Kongo, Asante, Maratha, Nzinga, Muhammad Ali, guano or Argentina; Adam Smith in two files; one file for Túpac Amaru, Sokoto, Mahdi or Cherokee together. Japanese and Russian expansion have no development.
- Suggested work: about 12 developments.
- Size: M

### G8. Unit weighting
- Severity: Medium
- Kind: weighting
- Official: unit bands as in the table.
- App: Units 7 and 8 are 13.7% each against 8–10%; Units 1, 2 and 9 are 6 to 7%. The timed test is 55 questions in 55 minutes, which matches.
- Suggested work: weight the timed draw to the bands.
- Size: S

### G9. Tiers differ only in form; mirrored wrong answers
- Severity: Medium
- Kind: level
- App: the generator ignores difficulty for cause and effect questions, so "hard" includes `apworld-wh-wh-coldwar-hard-q12` and `apworld-wh-wh-wwii-hard-q02`. Hard otherwise means ordering three dates. Many effect questions pair the key with its opposite (`apworld-wh-wh-wwi-hard-q07`, `apworld-wh-wh-colonial-easy-q02`, `apworld-wh-wh-globalization-easy-q02`, `apworld-wh-wh-wwii-medium-q07`).
- Suggested work: replace reversals with true but irrelevant statements; tier by reasoning.
- Size: M

### G10. Lessons and explanations
- Severity: Low
- Kind: other
- App: the three tier lessons of each skill are identical: 15 distinct lessons, each a list of dated developments. Explanations restate the table row.
- Suggested work: one lesson per official topic plus skill lessons on sourcing and comparison.
- Size: M

## Outside the specification, wrong or unsuitable
- `apworld-wh-wh-revolutions-hard-q05`: keys British abolition of 1833 as fitting the Haitian pattern of the enslaved freeing themselves; an act of Parliament does not fit. Arguable key.
- `apworld-wh-wh-imperialism-hard-q05`: keys Social Darwinism for a "civilizing duty"; topic 6.1 lists the civilizing mission separately.
- `apworld-wh-wh-coldwar-hard-q12`: the Cold War's end as a result of the Soviet collapse; the order is arguable.
- `apworld-wh-wh-industrial-medium-q02`: "Ottoman decline" is dated wording.
- Slavery, genocide, Israel and Palestine, and colonial violence are stated plainly and even-handedly. Nothing unsuitable, out of scope or in British spelling was found.

## Sample read
Beyond the pack: all 45 passage questions, 45 cause, effect and identification questions (one per skill and tier), the generator's full table of 148 developments, and 7 lesson files. Wrong answers for cause and description questions are written for their own question and believable; effect questions are weaker (G9).

## Not checked
- Facts were checked against my own knowledge, not sources.
- The pre-2027 free-response format was not shown on the pages read.
- The unit mix of the timed test, and `wrong_world.py` in full.
- Copyright status of any specific translation.
- The CED extract was cut off late in the exam section; a per-skill table there cannot be ruled out.
