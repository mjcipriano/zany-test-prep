# Brief for the blind readers, round v3.21

You read questions that another helper wrote or rewrote, as a well-prepared student and as a strict teacher. You have not seen them
before; that is the point. Read first: `docs/review-guide.md` and `docs/question-rules.md` in your worktree, and the parts "Your
workspace", "Added" and "Rules" of $S/BRIEF321.md (python, commits, what not to commit, the busy machine).

1. Which pieces: those whose log line ends in "(author)" for the exams named in your task:
   `grep '(author)' content/reviews/log/<name>.jsonl`. Build and index the exam first (generate_content, rebump_versions, review_log index).
2. `review_log.py blind --exam X <units> --keys <your tmp>/keys-X.jsonl > <your tmp>/sheet-X.txt`. For a computed type add `--per-unit 6`.
   Answer every question from the sheet alone, in batches, and write your answers AND your doubts to a file before you open the keys.
   Do not look at the source modules, the log's notes or the explanations before that.
3. Compare. For every difference decide who is right, by the text, by calculation or by a source; never assume that it is the key.
4. Then read each question again with its explanation and notes (`review_log.py sheet`): a second defensible option, a stem that gives
   the answer away, an option nobody would choose, a false or unsourced fact, a note that does not fit, a clumsy sentence, a wrong level.
   Spot-check the sources that the log names (open at least a third of them): does the page say it?
5. Fix what is wrong yourself, in the source module, with the smallest change that makes it right. Facts you add are looked up.
6. Log every piece under your own name, with your own basis, note "blind: n of n agreed" and what you changed. Your line replaces the author's
   (same log file name). Commit on your branch.
7. Report, at most 200 words: questions answered, agreements, every disagreement and who was right, what you changed, what is still open.
