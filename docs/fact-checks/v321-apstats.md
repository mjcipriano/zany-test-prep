# AP Statistics, the review of v3.21

28 December 2026. Everything here was read in one document, opened as a file:
*AP Statistics Course and Exam Description*, effective Fall 2026,
https://apcentral.collegeboard.org/media/pdf/ap-statistics-course-and-exam-description.pdf

The course was revised for 2026-27: five units and 55 topics. The nine-unit list no longer holds.

## Statements that decide an answer

| Code | What it says | Where it is used |
|---|---|---|
| 1.1.B.1 | The investigative question is not changed because of the results | `question-changed-later` |
| 1.7.A.6 | The pth percentile has p% of the data **less than or equal to** it | `sz_percentile`, whose old key counted only the values below |
| 1.7.D.1 | Two rules for outliers: 1.5 × IQR beyond a quartile, or more than 2 standard deviations from the mean | `two_outlier_rules`, the lesson on describing data |
| 1.10.D.2, .3 | Prospective: data gathered into the future. Retrospective: data from the past | `runners-ten-years`, `records-fifteen-years` |
| 1.10.D.5 | A confounding variable is associated with both the explanatory and the response variable | `coffee-shops-confounding`, the lesson on studies |
| 1.10.E.4, 1.13.D.2 | Without random selection, results reach only units similar to those studied | `notice-at-the-gym`, `yoga-or-stretching` |
| 1.12.A.2 to .6 | Voluntary response, undercoverage, nonresponse and response bias; convenience samples | the ten sampling terms |
| 1.13.A.3 | Placebo effect: mean response to a placebo minus mean response to no treatment | `drug-placebo-nothing` |
| 1.13.A.9 | Replication: more than one experimental unit for each treatment | `two-fields`, the term "replication" |
| 2.8.A.5 | A cumulative distribution gives the probability of being less than or equal to each value | `cumulative` |
| 2.12.A.3 | A randomization distribution comes from reassigning the responses to the groups many times | `randomization` |
| 3.3, 3.5, 3.12 | Normality condition: observed counts for an interval, np₀ for a one-sample test, the combined proportion for a two-sample test; each at least 10 | the families on conditions |
| 3.10.B.1.ii, 4.6.B.2 | A randomized experiment does not need the 10% condition | `two_prop_ci`, `two_mean_test_setup` |
| 3.14.A.2 | Chi-square distributions are skewed right, less so with more degrees of freedom | `chi_table`, the lesson |
| 4.1.B.3, 4.2.C.1.iii | n of at least 30, or no strong skewness and no outliers; for pairs, look at the differences | the families on means |
| 4.7 | The degrees of freedom of a two-sample t lie between the smaller n − 1 and n₁ + n₂ − 2 | `two_mean_interval` |
| 5.5.B.3 | The y-intercept may have no reasonable meaning when x = 0 is outside the data | `intercept_sense` |

## Differences to know about

- 3.14.D.1.iii asks for expected counts "greater than 5". The app says "at least 5", as the advice on the exam in the same document does.
  No question turns on an expected count of exactly 5.
- The topics on the binomial and the normal distribution (2.10, 2.11) do not mention the normal approximation to the binomial. The
  question type on it was replaced.
- The app defines the placebo effect as a response caused by the expectation of being treated. The description gives a difference between
  two averages. The questions are right under either.
- A paired t test is a one-sample t test of the differences (4.4.A.2), so "a one-sample t procedure" is never a wrong answer for paired data.

## Not looked up

- That a larger sample does not remove bias, that a periodic pattern spoils a systematic sample, that stratifying lowers the variability
  of an estimate, and that an interval and a two-sided test agree. These are standard, and the reviews that rest on them say `memory`.
- Everyday associations in the questions on correlation and shape (altitude and air pressure, incomes skewed to the right, ages at
  retirement skewed to the left). One of them was wrong and was replaced: shoe size and income are not unrelated among adults, because men
  have, on average, larger feet and higher incomes.
- The situations and the data in all questions are invented.
