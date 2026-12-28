# AP Macroeconomics: five answer choices, topics and sources (v3.21, 28 December 2026)

## Does the exam of May 2027 have four or five answer choices? Five.

All pages below were opened on 28 December 2026.

| Page | What it shows |
|---|---|
| Course and Exam Description, "Effective Fall 2026", V.1 (PDF made 3 June 2026), https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-and-exam-description.pdf | The exam section (p. 129) gives "60 multiple-choice questions" in 70 minutes and no number of choices. The sample questions (pp. 134 to 138), introduced as "examples of the kinds of multiple-choice questions found on the exam", are 15, and every one has the options (A) to (E). |
| Course Overview (PDF made 7 July 2026), https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-overview.pdf | One sample question, with options (A) to (E) and "Correct Answer: E". |
| The Exam, https://apcentral.collegeboard.org/courses/ap-macroeconomics/exam | "This is a hybrid digital exam"; Friday, 7 May 2027; "60 Questions \| 1 Hour 10 Minutes". The number of choices is not stated. |
| AP Course and Exam Changes, https://apcentral.collegeboard.org/courses/how-ap-develops-courses-and-exams/course-changes-overview | For AP English Language and AP English Literature: "Fall 2024—MCQ answer choices reduced from 5 to 4". For AP Macroeconomics and AP Microeconomics: "CED (Effective Fall 2026)" and no change of any kind. |
| Clarifications and Corrections (October 2026), https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-and-exam-description-clarifications.pdf | One correction, to topic 2.7: "The phases of a business cycle are contraction and expansion." Nothing on the exam. |
| Hybrid Digital AP Exams, https://apcentral.collegeboard.org/exam-administration-ordering-scores/administering-exams/digital-ap-exams/hybrid-digital | Lists both economics exams. The number of choices is not stated. |

No official page says "five" in words for this exam. The student page (apstudents.collegeboard.org) could not be opened from here, and
no question of a live exam was seen.

## Scope

- The course description lists 42 topics in six units. **Economic systems is not among them**: topic 1.1 is Scarcity, "define scarcity and
  economic resources". It belongs to Microeconomics.
- The one exclusion it states: calculating the producer price index (topic 2.4). Nothing here asks for it.
- *Present value* is not listed. Its row was replaced by the opportunity cost of holding money (EK MEA-3.A.4), which is.
- *Marginal analysis* is on the Microeconomics list only (CBA-2.B.1). It stays in the basics that the two courses share.

## Statements looked up for this round

| Statement in the course | Source | Result |
|---|---|---|
| The CPI overstates inflation because of substitution bias | CED, EK MEA-1.G.1 | confirmed |
| Fixed weights do not allow for buying more chicken when beef becomes dearer; unnoticed changes in quality add to the overstatement | https://en.wikipedia.org/wiki/Consumer_price_index_in_the_United_States | confirmed |
| Social Security benefits are adjusted each January by the CPI-W | same page | confirmed; "raised each year" was changed to "adjusted" |
| GDP leaves out unpaid work and does not show externalities or how income is shared | https://en.wikipedia.org/wiki/Gross_domestic_product, and CED, EK MEA-1.B.1 for nonmarket transactions | confirmed |
| M1 includes savings deposits (since 2020); M2 adds small time deposits and money market funds | `dec16-econ.md`, Federal Reserve H.6 | confirmed there. The course description sends its readers to the footnotes of that release |
| Money multiplier = money supply ÷ monetary base | CED, EK POL-2.A.5 | confirmed |
| The four parts of a bank's balance sheet used here (reserves, loans, securities; deposits) | https://en.wikipedia.org/wiki/Fractional-reserve_banking, balance sheet of ANZ National Bank | confirmed |
| Fiscal expansion raises interest rates and monetary expansion lowers them, so that together the change in rates is uncertain | CED, EK POL-1.D.8, POL-3.C.2; sample question 10 has the same logic | confirmed |
| Unexpected inflation moves wealth from lenders to borrowers | CED, EK MEA-1.H.1 | confirmed |
| The aggregate production function: output per worker rises with physical and human capital per worker; better technology moves the curve | CED, EK MEA-2.B.4, B.5 | confirmed. That the gains shrink: https://en.wikipedia.org/wiki/Economic_growth, "diminishing returns to capital" |
| Current account = net exports + net income from abroad + net unilateral transfers; CA + CFA = 0; money in is a credit | CED, EK MEA-4.A.1, A.6 | confirmed |
| A tariff on foreign goods lowers the supply of the home currency | CED, EK MKT-5.E.1 | confirmed |
| Funds flow to the country with the higher real interest rate; that adds to its loanable funds and moves its net exports | CED, EK MKT-5.G.1, MKT-4.E.2, MKT-5.F.1 | confirmed |
| U.S. consumer prices fell by about a quarter in the early 1930s | search summary only: BIS Quarterly Review, March 2015, "almost a quarter" from 1929 to 1933 | not opened |
| Older workers change jobs less often | search summary only: BLS, tenure of 9.6 years at ages 55 to 64 and 3.0 years at 25 to 34 (January 2026) | not opened |
| Banks trade trillions of dollars of currency a day | https://en.wikipedia.org/wiki/Foreign_exchange_market, $9.6 trillion a day in April 2025 | confirmed |

All countries, people, firms, budgets and national accounts in the new questions are invented.

## How the answers were checked

- `tools/tests/test_macro_families.py` works out every computed type a second time from what the student sees: the prompt, the rows of the
  table, or the lines of the graph crossed again as straight lines. 120 draws a tier, exactly one right choice in each.
  It found one real fault while this was written: in `tm_jobless` two options gave the same rate for different reasons.
- `test_ap_reason.py` does the same for the chains of effects, the two-shift questions and the older tables.
- The four free-response tasks were solved by hand, and the points where the curves of their figures cross were computed.
- The new graphs (business cycle, production function, AD-AS shifts, five-point PPC and Phillips curves) were looked at as the app draws
  them, 360 points wide, light theme.

## Not checked

- No question of a real exam was read, beyond the samples in the course description.
- The new written questions have been read only by their author.
