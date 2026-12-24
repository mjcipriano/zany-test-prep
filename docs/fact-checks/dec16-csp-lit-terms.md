# AP CSP course and the 48 AP Lit terms: check against sources

Report of the second agent (the first was cut off after about 70 minutes and left no report).
Appended to as the work goes. Newest sections at the bottom.

## 0. What the first agent left, and whether it is sound (checked 16 Dec, 12:10)

Reconstructed from `git diff`, the backups in `verify/csp_bak/`, the fix specifications in
`verify/csp_edit/` and the tracing files in `verify/csp_trace/`. It recorded no source URLs.

Mechanical state of its uncommitted edits (all pass):

- `csp_gen`, `csp_code`, `csp_extra`, `wrong_more_csp`, `wrong_more_lit`, `wrong_concepts`, `lit_gen` import.
- `python3 tools/generate_content.py --exam apcsp`: 42 lessons, 966 questions.
- `python3 tools/validate_content.py --exam apcsp`: "all content checks passed" (right answer longest 0.38, positions A .22 B .23 C .30 D .24).
- `nstat.py csp`: 131 terms, none missing, no flags (definition right longest 0.12, shortest 0.07; situation right longest 0.22, shortest 0.07).
- `nstat.py lit`: 48 terms, none missing, no flags (definition longest 0.23, shortest 0.10; situation longest 0.20, shortest 0.08).

What it had done:

1. Pseudocode form: every `IF (` and `REPEAT UNTIL (` became `IF(` and `REPEAT UNTIL(` (the reference sheet prints no space). Still to do by me: compare every construct with the current sheet and record the URL.
2. Tracing (checklist item 3): `csp_trace/draw.py` draws 300 per tier for the 12 code and robot families with a fixed seed (10,800 draws); `interp.py` is an interpreter for the sheet's pseudocode that reads the printed listing and shares no code with the generators; `check.py` recomputes every keyed answer with it and checks four distinct choices. `hand/*.txt` holds its hand-traced answers for the first 20 draws per tier of each family (720 traces). I re-ran all three: the present code draws the same listings and keys as the ones it traced (only the wording of the easy `cp_search` prompt differs), `check.py` reports "problems: none" on all 10,800, and the 720 hand answers agree with the keys 720/720.
3. Wrong choices of the code families: it added wrong answers that come from named tracing mistakes to `cp_assign`, `cp_cond`, `cp_loop`, `cp_list`, `cp_proc`, `cp_search`, `cp_each`, `cp_robot_count`, so fewer choices are the generic off-by-one filler (now 0 to 0.33 of wrong choices per family and tier; `cp_cond` easy is the highest). `cp_bool` medium and hard now vary the operators so that no one pair of values is the usual answer. `cp_robot_count` easy became a program with no loops.
4. `cp_search` easy prompt reworded ("and stops when it finds it. How many elements does it examine in all?").
5. Concept rows changed: `scalability` (second situation was a failure to scale, now an example), `trace` renamed `hand tracing`, `IP address` example now 203.0.113.25 (was the private address 172.16.254.1), `open access` (definition and second situation), `strong password` (definition now the course's: easy to remember, hard to guess), `condition-controlled loop` spacing.
6. Wrong answers changed: 44+3+4 third wrong definitions and 14+13+4 near misses in `wrong_more_csp.py` (`csp_spec.py` to `csp_spec4.py`), four first/second wrong definitions in `wrong_concepts.py` (`sampling`, `order of operations`, `condition-controlled loop`, `insert`, `linear search`), 14 third definitions and 8 near misses in `wrong_more_lit.py` (`lit_spec.py`, `lit_spec2.py`).
7. Coverage: it added 11 terms with all their wrong answers: program output, program specification, testing (Development); modularity, application program interface (Lists & Procedures); decidable problem (Algorithms); Internet, sequential computing, speedup (Networks); computer virus, decryption (Safe Computing).
8. Two-answer questions: `csp_trace/two.py` (100 draws per tier per topic, 3,000 draws). I re-ran it: 0 problems, every statement shown is either a real definition/situation (keyed true) or a written wrong one (keyed false).

What it had not done (my list):

- No source URL recorded for anything. All of items 1, 2 and 5 need their sources written down, and the rows it did not touch need checking.
- The four literary tables in `lit_gen.py` were backed up (`csp_bak/lit_tables.before.txt`) but not edited; quotations there are unverified as far as the files show.
- The six reading passages and their 30 questions: no trace of a check.
- Teaching cards: no trace of a check.
- Coverage list against the Big Ideas: terms were added but no list of what is missing or thin was written.

## 1. Sources fetched (16 Dec)

- CED: AP Computer Science Principles Course and Exam Description, https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-course-and-exam-description.pdf (read in four parts; Essential Knowledge codes below are from it).
- Reference sheet: https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-exam-reference-sheet.pdf
- Exam page: https://apcentral.collegeboard.org/courses/ap-computer-science-principles/exam (70 questions, 120 minutes, 4 options: 57 single-select, 5 on one reading passage about a computing innovation, 8 select-two; Create task and written response are the other 30%). The page also announces a redesign of the course for 2027-28. Nothing in the app needs changing for the May 2027 exam; the coordinator should note the redesign in `docs/roadmap.md`.
- Big Idea weights (CED): 1 Creative Development 10-13%, 2 Data 17-22%, 3 Algorithms and Programming 30-35%, 4 Computer Systems and Networks 11-15%, 5 Impact of Computing 21-26%.

## 2. CSP terms: definitions and both situations (item 1). All 131 rows read against the CED.

Result: every definition agrees with the CED statement named; every situation is an example of its own term. One situation changed by me, six changed by the first agent (all confirmed).

| Topic | Terms and the CED statement each definition was checked against |
|---|---|
| Creative Development | program input CRD-2.C.1; event CRD-2.C.2-3; user interface (CED unit text, CRD-2.B.4); iterative CRD-2.E.3; incremental CRD-2.E.4; documentation CRD-2.G.1; comment CRD-2.G.2; pair programming CRD-1.B.2 (named there as a common model of collaboration; the two roles are the standard description); syntax error CRD-2.I.2; logic error CRD-2.I.1; run-time error CRD-2.I.3; overflow error CRD-2.I.4; program output CRD-2.D.1; program specification CRD-2.F.5; testing CRD-2.J.1-2 (boundary values, as situation 1 uses) |
| Binary & Data Representation | bit DAT-1.A.3; byte DAT-1.A.4; binary number DAT-1.C.1-5; analog data DAT-1.A.8; digital data DAT-1.A.2, A.9; sampling DAT-1.A.10; abstraction DAT-1.A.5; roundoff error DAT-1.B.3; character encoding DAT-1.A.6-7; pixel (standard term; colour representation DAT-1.A.6); lossless DAT-1.D.4; lossy DAT-1.D.5 |
| Extracting Information | information DAT-2.A.1; metadata DAT-2.B.1; data set (standard); data cleaning DAT-2.C.2, C.4; filtering DAT-2.D.4, D.6; transformation DAT-2.D.6; visualization DAT-2.D.2; correlation DAT-2.A.3; data bias DAT-2.C.5; scalability CSN-1.B.6, DAT-2.C.8; citizen science IOC-1.E.3; crowdsourcing IOC-1.E.4, E.6 |
| Variables & Expressions | variable AAP-1.A.1; assignment AAP-1.B.1-3; initialization (standard); data abstraction AAP-1.D.1-4; expression AAP-2.B.3-4; arithmetic operator AAP-2.C (statement number not confirmed); modulus AAP-2.C.2 (17 MOD 5 = 2); order of operations AAP-2.B.5, C.4; Boolean value AAP-2.E.1; string AAP-1.C.4; concatenation AAP-2.D.1; substring AAP-2.D.2 |
| Selection & Iteration | sequencing AAP-2.B.1; selection AAP-2.G.1; iteration AAP-2.J.1; hand tracing CRD-2.I.5; conditional AAP-2.H.1-3; nested conditional AAP-2.I.1; Boolean expression AAP-2.E, F; relational operator AAP-2.E.2; logical operator AAP-2.F.1-5; counted loop AAP-2.K.2; condition-controlled loop AAP-2.K.3, K.5; infinite loop AAP-2.K.4 |
| Lists & Procedures | list AAP-1.C.1; element AAP-1.C.2; index AAP-1.C.3, D.8 (from 1); traversal AAP-2.O.1-3; append, insert (reference sheet); procedure AAP-3.A.1; parameter, argument AAP-3.A.3; return value AAP-3.A.2; procedural abstraction AAP-3.B.1, B.7; library AAP-3.D.1; modularity AAP-3.B.3; API AAP-3.D.4-5 |
| Algorithms & Efficiency | algorithm AAP-2.A.1; simulation AAP-3.F.1-2; random AAP-3.E.1; linear search AAP-2.O.5; binary search AAP-2.P.1-3; efficiency AAP-4.A.3; reasonable/unreasonable time AAP-4.A.7; heuristic AAP-4.A.9; optimization, decision problem AAP-4.A.2; undecidable AAP-4.B.2-3; decidable AAP-4.B.1 |
| Networks & the Internet | computer network CSN-1.A.3; packet CSN-1.C.1-2; routing CSN-1.A.6; protocol CSN-1.B.3; IP, TCP CSN-1.C.4 (TCP is reliable, in order and retransmits lost segments: RFC 9293, https://www.rfc-editor.org/rfc/rfc9293); WWW CSN-1.D.1-3; bandwidth CSN-1.A.7; fault tolerance CSN-1.E.5; redundancy CSN-1.E.2-3; parallel CSN-2.A.2; distributed CSN-2.A.3; Internet CSN-1.B.1; sequential CSN-2.A.1, A.5; speedup CSN-2.A.7 |
| Impact of Computing | computing innovation CRD-1.A.1; unintended consequence IOC-1.A.3, B.1-6; digital divide IOC-1.C.2; computing bias IOC-1.D.1; targeted advertising IOC-1.B.1; digital footprint (standard; IOC-2.A.13); intellectual property IOC-1.F.1-3; copyright (U.S. Copyright Office, https://www.copyright.gov/what-is-copyright/); Creative Commons, open source, open access IOC-1.F.5; plagiarism IOC-1.F.4 |
| Safe Computing | PII IOC-2.A.1; cookie IOC-2.A.7; encryption, decryption, symmetric, public key IOC-2.B.5; certificate authority IOC-2.B.6; multifactor authentication IOC-2.B.3-4; strong password IOC-2.B.2; phishing IOC-2.C.1; keylogging IOC-2.C.2; malware IOC-2.B.9; rogue access point IOC-2.C.3-4; computer virus IOC-2.B.8 |

Numbers and facts inside situations, checked: 1101 = 13; 8 bits = 256 values; ASCII "A" = 65; 0.1 + 0.2 = 0.30000000000000004 in double precision (computed here in Python 3; why 0.1 has no exact binary form: https://docs.python.org/3/tutorial/floatingpoint.html); 44,100 samples a second is the CD audio rate; 8-bit counter wraps after 255 and a 16-bit one after 65,535; 17 MOD 5 = 2; 3 + 4 * 2 = 11; a million sorted items need about 20 binary-search checks (2^20 = 1,048,576); 7,919 is prime (the 1,000th prime); speedups 60/20 = 3 and 50/20 = 2.5 (CSN-2.A.7); 4 + 6 + 5 = 15 s (CSN-2.A.5); 203.0.113.25 is in the block reserved for documentation (RFC 5737, https://www.rfc-editor.org/rfc/rfc5737), so it names no real machine and, unlike the 172.16.x.x address it replaced, is not a private address.

Changes to rows:
- (first agent, confirmed) scalability second situation; trace renamed hand tracing (the CED's term, CRD-2.I.5); IP address example; open access now "research ... few limits on its use" (IOC-1.F.5) and its second situation no longer a government data release; strong password now the CED's definition (IOC-2.B.2); REPEAT UNTIL( spacing.
- (mine) decidable problem, second situation: "whether or not the list contains the number 7" could be read as linear search; now "For any word whatever, one procedure reports correctly whether or not it reads the same backward as forward."

## 3. CSP wrong definitions and near misses (item 2): all 393 wrong definitions and 393 near misses read.

The first agent replaced 51 third definitions (mostly because the third repeated the first or second in other words) and 31 near misses; all read and kept. No "causal experiment offered as not correlation" remains (correlation's near misses: one town only; two tables joined; no pattern). Five near misses changed by me (`verify/csp_edit/fix5.txt`):

| Term | Was | Why | Now |
|---|---|---|---|
| data set | A chart shows rainfall by month. | a chart of twelve monthly values does show a small data set | A sentence in a report says that June was the wettest month. |
| selection | A block of code repeats again and again until a counter reaches the value 10. | a REPEAT UNTIL does use a condition to decide whether its block runs | A block of code repeats exactly ten times, one pass after another, and then the program ends. |
| conditional statement | A REPEAT UNTIL block keeps asking until the input is valid. | same trap | A REPEAT 3 TIMES block asks for a password three times in a row. |
| list | A program stores the word "Tuesday" under one name. | a string is itself an ordered sequence of values (AAP-1.C.4) | A program stores the single number 68 under the name today. |
| phishing | A fake Wi-Fi hotspot captures traffic in a café. | a fake hotspot also poses as something trusted | A thief looks over a shopper's shoulder as she types her PIN. |

Kept after thought: multifactor authentication's "a password and then a second password" (two proofs of one kind are one factor: NIST glossary, https://csrc.nist.gov/glossary/term/multi_factor_authentication; our definition says "kinds of proof").

## 4. The 48 literary terms (item 2): definitions, both situations, 144 wrong definitions, 144 near misses, every quotation

Texts used: the Project Gutenberg copies already on this machine in `/home/claude/work/lit/` and `lit2/pg/` (the same editions `tools/audit/extract_lit_texts.py` reads: Palgrave's Golden Treasury, the Oxford Book of English Verse, Shakespeare's Sonnets, Hardy's Poems of the Past and the Present, A Christmas Carol, Pride and Prejudice, Middlemarch, Heart of Darkness, The Importance of Being Earnest, Jane Eyre, Macbeth), plus one text fetched from GITenberg and five lines confirmed on the web. No row of the four tables in `lit_gen.py` needed changing, so that file is untouched by me.

Quotations, each found in a text (file:line of the local copy, or URL):

| Quoted in | Phrase | Found |
|---|---|---|
| iambic pentameter S1 | That time of year thou mayst in me behold | sonnets.txt:1272 (Sonnet 73, l. 1). Scanned: ten syllables, stress on 2, 4, 6, 8, 10 |
| iambic pentameter near miss | I wander’d lonely as a cloud | golden.txt:11557, obev.txt:23131 (both print "wander'd"). Scanned: eight syllables, four iambs, so tetrameter: a true near miss |
| iambic pentameter near miss | Tyger Tyger, burning bright | https://www.poetryfoundation.org/poems/43687/the-tyger (Blake's spelling; the OBEV modernizes to "Tiger, tiger"). Scanned: seven syllables, stress on 1, 3, 5, 7: trochaic |
| couplet S1 | "strong" / "long" | sonnets.txt:1284 (Sonnet 73 closing couplet) |
| volta S1 | ninth line begins "Yet" | sonnets.txt:532 (Sonnet 29, l. 9) |
| volta S2, enjambment S1 | "then on the shore / Of the wide world" | golden.txt:8942 (Keats, "When I have fears") |
| alliteration S1; onomatopoeia near miss | lone and level | golden.txt:11239 (Shelley, "Ozymandias") |
| alliteration S2 | The furrow followed free | Gutenberg #151 via https://raw.githubusercontent.com/GITenberg/The-Rime-of-the-Ancient-Mariner_151/master/151.txt l. 173 (the OBEV prints "follow'd"; the table follows the 1834 text) |
| assonance near miss | a fair field full of folk | Piers Plowman, Prologue, in modern spelling: https://chaucer.fas.harvard.edu/pages/piers-plowman-prologue.md. Four f's, four different vowels: alliteration, not assonance |
| metaphor S1 | the twilight of such day | sonnets.txt:1276 |
| metaphor near miss | nothing like the sun | sonnets.txt:2240 (Sonnet 130): a denied simile, not a metaphor |
| simile S1 | solitary as an oyster | carol.txt:120 |
| simile S2 | like strings from broken lyres | hardy.txt:2854 ("from" in this 1901 edition; later collected editions print "of") |
| simile near miss | a ghostly galleon | https://www.poetryfoundation.org/poems/43187/the-highwayman (Noyes, 1906): metaphor |
| personification S1 | daffodils toss their heads in a dance | golden.txt:11569 (paraphrase of "Tossing their heads in sprightly dance") |
| personification S2 | the night's starr'd face | golden.txt:8932 |
| conceit S2 | a flea is a marriage bed | https://www.poetryfoundation.org/poems/46467/the-flea ("Our marriage bed, and marriage temple is") |
| apostrophe S1; paradox S1 | Death, be not proud / Death, thou shalt die | obev.txt:9354, 9367 |
| apostrophe S2 | O wild West Wind | golden.txt:13067 |
| hyperbole S1 | "ten thousand" ... "at a glance" | golden.txt:11568 |
| hyperbole near miss | "a scratch" of a deadly wound | Romeo and Juliet 3.1, https://www.folger.edu/explore/shakespeares-works/romeo-and-juliet/read/3/1/ : understatement |
| understatement near miss | till a' the seas gang dry | golden.txt:6804 (Burns): hyperbole |
| symbol near miss | like a red, red rose | golden.txt:6796: simile |
| paradox S2 | gives one position, and prevents one from keeping it up | earnest.txt:789 |
| allusion S1 | sleeves of the Virgin in Italian paintings | mm.txt:184 (Middlemarch ch. 1) |
| verbal irony S1 | a truth universally acknowledged | pp.txt:41 |
| first-person S1 | We four affectionately watched his back | hod.txt:57 |
| first-person S2 | There was no possibility of taking a walk that day. | janeeyre.txt:189 |
| omniscient near miss | Reader, I married him. | janeeyre.txt:20531: a first-person narrator, so not omniscient |
| omniscient S1 | what passers-by's dogs seem to think | carol.txt:145 |
| foil S1 | more common-sense | mm.txt:190 |
| stage direction S1 | [Makes a note in her book.] | earnest.txt:782 |
| stage direction S2 | [Exit, pursued by a bear.] | The Winter's Tale 3.3; the Folger text prints "He exits, pursued by a bear" (https://www.folger.edu/explore/shakespeares-works/the-winters-tale/read/3/3/); the table gives the traditional Folio form in modern spelling. Not changed |
| soliloquy S2, comic relief S1 | the dagger; the porter | macbeth.txt:1282, 1478 |

Definitions: britannica.com is blocked from this machine, so I compared six of the poetics and figures definitions with the Poetry Foundation glossary, and they agree: sonnet (14 lines, with a turn of thought; https://www.poetryfoundation.org/education/glossary/sonnet), caesura (a pause within a line; .../glossary/caesura), conceit (an intricate metaphor, with Donne's compass as the example our first situation also uses; .../glossary/conceit), apostrophe (an address to a dead or absent person or a personification; .../glossary/apostrophe), blank verse (unrhymed iambic pentameter; .../glossary/blank-verse), enjambment (running over from one line to the next without terminal punctuation; .../glossary/enjambment). The other 42 definitions are the standard ones and I found none to dispute, but I did not open a page for each.

Wrong definitions and near misses: the first agent replaced 14 third definitions (they repeated an earlier wrong definition or were not believable) and 8 near misses; all read and kept. Two more changed by me (`verify/csp_edit/fix_lit3.txt`), both for the same reason: the word "apostrophe" also names the punctuation mark, so a wrong choice built on that sense is true of the word and a careful student could defend it.

| Term | Was | Now |
|---|---|---|
| apostrophe, third wrong definition | a mark showing that letters have been left out | a sentence broken off short, as if the speaker could not go on |
| apostrophe, near miss 1 | A poet writes "o'er" for "over" to keep the meter. | A poet tells the reader about a skylark's song and never once speaks to the bird. |

Looked at and kept: paradox's wrong definition "a pair of opposite words set side by side, such as 'cold fire'" (that is oxymoron); hyperbole's near miss "like a sleeping giant" (a simile of shape); onomatopoeia's near miss with the coined word "unfriend" (a made-up case; the word is in fact old, which does not matter to the question).

`nstat.py lit` after the edits: 48 terms, no flags, definition right longest 0.23, shortest 0.10; situation right longest 0.20, shortest 0.08.

## 5. Pseudocode and tracing (item 3)

Reference sheet compared construct by construct (URL in section 1). I listed every distinct line shape in all 10,800 draws (`csp_trace/draws_final.json`) and matched each to the sheet:

| Sheet | In the app | Verdict |
|---|---|---|
| `a ← expression` | `a ← 12`, `x ← x * 3`, `q ← (n − r) / 6`, `p ← (x < z)` | same |
| `DISPLAY(expression)`, value followed by a space | `DISPLAY(x)`; two DISPLAYs keyed as "9 11" | same |
| `a + b`, `a - b`, `a * b`, `a / b`, `a MOD b` (MOD ranks with * and /) | same operators; `/` only where the result is whole; MOD only with a ≥ 0, b > 0 (the independent interpreter asserts this) | same; the app prints the minus as "−" |
| `=`, `≠`, `>`, `<`, `≥`, `≤`; `NOT`, `AND`, `OR` | same symbols and words | same |
| `IF(condition)` / `{ }` / `ELSE` / `{ }`, braces on their own lines | same (the first agent removed the space after IF) | same |
| `REPEAT n TIMES`, `REPEAT UNTIL(condition)` | same (space after UNTIL removed by the first agent) | same |
| `aList ← [v1, v2, ...]`, `aList[i]`, `aList[i] ← x`, index from 1 | same | same |
| `INSERT(aList, i, value)`, `APPEND(aList, value)`, `REMOVE(aList, i)`, `LENGTH(aList)` | same, with the sheet's shifting rules | same |
| `FOR EACH item IN aList` | same | same |
| `PROCEDURE procName(parameter1, ...)`, `RETURN(expression)` | same | same |
| `MOVE_FORWARD()`, `ROTATE_LEFT()` (counterclockwise), `ROTATE_RIGHT()` (clockwise), `CAN_MOVE(direction)` with left, right, forward, backward | same; a move into a blocked square or off the grid ends the program, and every keyed program is one that runs to its end | same |
| `INPUT()`, `RANDOM(a, b)` | not used in traced programs (their output would not be fixed) | n/a |

Tracing:
- Independent interpreter (`csp_trace/check.py`, reads only the printed listing): 300 draws per tier for each of 12 families, seed `csp-verify-<family>-<tier>-20261216`; after all edits below, "problems: none" for all 10,800 (keys agree; four distinct choices everywhere).
- Hand traces, first agent: draws 0 to 19 of every family and tier, 720 traces in `csp_trace/hand/`, 720/720 agree with the keys. I confirmed the listings they were made from are the ones the code still draws, except where I changed a family (next lines).
- Hand traces, mine (from the printed listing, in my head, answers written to `csp_trace/hand2/` before comparing): draws 20 to 22 of every family and tier, 108 traces, 108/108 agree. After my change to `cp_bool` medium its draws differ, so I traced its new draws 0 to 19: 20/20. After my change to `cp_search` hard: its new draws 0 to 19 worked by hand: 20/20.
- So each family and tier has at least 20 hand traces on the current listings (23 for most).

Defects found and fixed in the code families (`csp_code.py`, `csp_extra.py`):
1. **Binary search, a second defensible answer.** Medium asked "about how many elements must it examine?" and the off-by-one filler put the right answer's neighbour among the choices (500 items: 7, 8, 9, 500 with 9 keyed). With "about" in the question, 8 can be defended. Now a helper `ask_about` keeps every wrong choice at least 2 away and adds no slip; the wrong choices are 1, 2, half the count, the list size, half and a quarter of it, each with its own note. 0 of 300 draws now have a neighbour; the right answer is smallest/2nd/3rd/largest 64/99/81/56 times.
2. Hard, form one said "About how many checks does it need at most on a list k times as long?" with choices one apart. The answer is exact (checked for every size by exhaustive search in `check.py`), so "About" is gone.
3. Hard, form two asked "about how many fewer items" with 99 and 100 next to 93. Reworded with exact premises: "A sorted list holds N items. A binary search of it examines at most k items. In the worst case, how many more items than that does a linear search of the same list examine?"
4. `cp_robot_fix` hard named a turn as "the second ROTATE_LEFT()" when the program held one ROTATE_RIGHT and one ROTATE_LEFT (251 of 382 such choices). Now "Replace the second turn, ROTATE_LEFT(), with ROTATE_RIGHT()".
5. `cp_bool` medium could print the same comparison twice in one line ("(x < y) AND (x < y)"); such draws are now redrawn.
6. More wrong choices that come from a named mistake, so fewer generic off-by-one fillers: `cp_cond` easy 0.33 to 0.11 of wrong choices, `cp_cond` hard 0.26 to 0.03, `cp_binary` easy 0.22 to 0.08 (place values taken as 1, 2, 3, 4; the number of digits). Filler that remains (highest: `cp_each` hard 0.26, `cp_list` easy 0.25, `cp_binary` hard 0.24) is the off-by-one or off-by-two slip that `ap_core.by_rank` adds on the side where a family has too few wrong answers of its own; rule 3 of `docs/question-rules.md` allows it. Not removed.

Not changed: `cp_search` shows large choices without a thousands comma ("1000" beside "1,000" in the question); cosmetic.

## 6. Reading passages, two-answer questions (item 4) and teaching cards (item 5)

Reading sets (`csp_extra.py`, six passages of 109 to 135 words, 30 questions): all read. Each is an invented innovation in an invented place, so its counts (200 stations, forty thousand patients, four minutes) are not facts about the world. Every question has one answer the passage supports and three it does not; the five quotations in prompts and explanations ("the last four weeks of trips", "about half as often as before", "rose by a tenth", "did not foresee", "was built from the records of forty thousand earlier patients whose outcomes were known") occur word for word. Right answer longest in 7 of 30, never the shortest (0 of 30; chance would be 7 or 8), which I left alone.

One change. "Ward Signal" said its light-based wrist sensor "gave less reliable pulse readings on darker skin". The documented problem is with blood-oxygen readings from pulse oximeters (FDA: https://www.fda.gov/medical-devices/products-and-medical-procedures/pulse-oximeters, which lists skin pigmentation among the causes of inaccuracy and records the agency's concern that the devices "may be less accurate in individuals with darker skin pigmentation"). For pulse rate the evidence is mixed. The sensor now records "pulse, blood oxygen and movement" and gave "less reliable oxygen readings on darker skin"; the explanation of question 4 follows. No answer changed.

Exam format against the exam page (section 1): one reading set of five questions and eight two-answer questions, as the course's `sets` and `quotas` assume. I did not open `ap_exams*.py` (not my file).

Two-answer questions: `csp_trace/two.py`, 100 draws per tier for each of the 10 concept topics (3,000 draws), re-run after all my edits: 0 problems. In every draw the two lines keyed true are a term with its own definition or one of its own two situations, the other two lines are a term with a wrong definition or a near miss written for that same term, and the four choices are distinct pairs. The six pairs are keyed 481 to 522 times each. Since every real row and every written wrong item was read in sections 2 and 3, the true lines are true and the false ones false.

Teaching cards: the ten concept cards are built by `concept_gen.topic` from each topic's intro, its first eight definitions and its first situation, all covered in section 2. Intros read against the CED: "Every algorithm is built from three things: steps in order, choices, and repetition" (AAP-2.A; statement number from memory); "The Internet is a network of networks" (CSN-1.B.1). One intro changed: Algorithms said that "a few [problems] have none at all"; undecidable problems are not few, so it now reads "for some no algorithm exists at all" (AAP-4.B). The four hand-written cards in `csp_extra.CARDS` agree with the reference sheet: REPEAT UNTIL tests before each pass (AAP-2.K.5); index from 1; INSERT shifts right, REMOVE left; a blocked move ends the program; worked examples recomputed (p false, q true; 3, 11, 13; two right, one up).

## 7. Coverage against the five Big Ideas (item 6)

Sixteen terms have now been added in this round, the limit: 11 by the first agent, 5 by me. All have two situations, three wrong definitions, three near misses and their `OVERLAPS` entries; `nstat.py csp` reports 136 terms, none missing, no flags (definition right longest 0.12, shortest 0.08; situation right longest 0.21, shortest 0.07).

| Added by | Term (topic) | CED statement |
|---|---|---|
| first agent | program output; program specification; testing (Creative Development) | CRD-2.D.1; CRD-2.F.5; CRD-2.J.1-2 |
| first agent | modularity; application program interface (Lists & Procedures) | AAP-3.B.3; AAP-3.D.4-5 |
| first agent | decidable problem (Algorithms) | AAP-4.B.1 |
| first agent | Internet; sequential computing; speedup (Networks) | CSN-1.B.1; CSN-2.A.1, A.5; CSN-2.A.7 |
| first agent | computer virus; decryption (Safe Computing) | IOC-2.B.8; IOC-2.B.5 |
| me | debugging (Creative Development) | CRD-2.I.5 (test cases, hand tracing, extra output statements) |
| me | computing device; computing system; path; HTTP (Networks) | CSN-1.A.1; CSN-1.A.2, A.4; CSN-1.A.5; CSN-1.D.2 |

Why these five: Big Idea 4 is 11 to 15% of the exam and had one topic that skipped the first four vocabulary statements of CED topic 4.1; Big Idea 1 named four kinds of error and no word for finding and fixing them.

What is still missing or thin, by CED topic (nothing below was added; the limit is used up):

- **Big Idea 1.** 1.1 Collaboration: only pair programming; nothing asks why varied perspectives and consulting users improve a program (CRD-1.A, CRD-1.B). 1.2: no term for "program", "code segment", "program behavior" or event-driven programming (CRD-2.B, 2.C.5). 1.3: acknowledging code written by others (CRD-2.H) appears only inside one situation.
- **Big Idea 2.** 2.2 Compression: the two terms only; nothing asks which kind to choose for a given need (DAT-1.D.6-8), or that fewer bits need not mean less information (DAT-1.D.1-3). 2.3: "correlation does not show causation" rests on one term. 2.4: combining data sources, classifying and clustering (DAT-2.E.3) have no term. Overflow error is taught under Creative Development, where the CED also lists it.
- **Big Idea 3.** 3.15 Random values: one term; no question asks which results `RANDOM(a, b)` can give, a regular exam question. 3.16 Simulations: one term; nothing on a simulation's simplifying assumptions or bias (AAP-3.F). 3.4 Strings: terms only (the reference sheet has no string operations, so no program family uses them). Everything else in 3.1 to 3.18 has terms, a program family, or both.
- **Big Idea 4.** UDP is named by the CED (CSN-1.C.4) and has no term. 4.3: there is no calculation family for the time of a parallel solution or its speedup (CSN-2.A.5-7), which the exam asks with numbers; only the two speedup situations carry numbers. That would be a new family, not a term.
- **Big Idea 5.** Authentication as a general idea, and the collection of location and search history (IOC-2.A.2-7, A.14), are reached only through cookie, PII, digital footprint and targeted advertising. 5.1 to 5.5 are otherwise covered, and the reading set practises them.

## 8. Final state (16 Dec)

All pass after the last edit:
- `python3 tools/generate_content.py --exam apcsp`: 42 lessons, 966 questions. `python3 tools/validate_content.py --exam apcsp`: all content checks passed (positions A .26 B .25 C .24 D .25).
- `python3 tools/audit/automated_checks.py --exam apcsp`: families with failures 0 of 112. `quality_report.py --exam apcsp --tells`: longest 0.25, shortest 0.16, numeric low/high 0.17/0.21.
- `python3 -m unittest tools.tests.test_batch3 tools.tests.test_wrong_answers`: 49 tests, OK.
- `nstat.py csp` and `nstat.py lit`: no flags. `csp_trace/check.py` on a fresh 10,800 draws: problems none. `csp_trace/two.py`: 3,000 draws, 0 problems.

Files I changed: `tools/content_gen/csp_gen.py`, `csp_code.py`, `csp_extra.py`, `wrong_more_csp.py`, `wrong_more_lit.py`, and the `csp` block of `wrong_concepts.py` (five lines added after `decryption`, by Edit). `lit_gen.py` and the `lit` block of `wrong_concepts.py`: read, not changed. The regenerated files under `content/exams/apcsp/` are in the working tree. Nothing committed.

Not done, or not certain:
- 42 of the 48 literary definitions were not compared with an outside glossary page (section 4).
- I did not re-do the first agent's 720 hand traces; I checked that they are of the current listings and agree with the keys, and added 148 of my own.
- Off-by-one filler remains in some program families (section 5, point 6).
- Reading sets: the right answer is never the shortest choice (0 of 30).
- `[Exit, pursued by a bear.]` is the traditional form; modern editions vary (section 4).
- The full test suite and the Dart checks were not run (other agents' files are in flux); only the two test modules above.

For the coordinator:
- The whole of `apcsp` needs its bundle rebuilt and version bumped at integration; I ran only generate and validate for `apcsp`.
- `docs/roadmap.md` / `PROGRESS.md`: CSP now has 136 terms; AP Central announces a redesigned CSP course for 2027-28 (exam page, section 1), which will need a fresh check of format and content next year.
- Possible later work: a parallel-time and speedup calculation family, and a `RANDOM(a, b)` family (section 7).
