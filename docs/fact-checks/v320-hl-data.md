# Hard-tier teaching screens: AP Statistics, Macroeconomics, Microeconomics, CS Principles (hl-data)

27 December 2026. Modules `tools/content_gen/hard_lessons_stats.py`, `hard_lessons_econ.py`,
`hard_lessons_csp.py`; test `tools/tests/test_hard_lessons_data.py`.

The lines were first written from search results and earlier notes. The PDFs were read later the same day: **read** gives the printed page.
Editions and the corrections that followed are in `v320-verify-ap.md`.

- **gap report** / **earlier note** / `dec16-...`: an earlier file in this repository whose author read the course
  description through a summarizing fetch in December 2026.
- **computed**: arithmetic, geometry of straight lines, or a program run, in the test.

The points still to be confirmed on the page itself are at the end.

## Course descriptions in force

| Course | Document | Basis |
|---|---|---|
| Statistics | Course and Exam Description, Effective Fall 2026 (five units; first exam May 2027), https://apcentral.collegeboard.org/media/pdf/ap-statistics-course-and-exam-description.pdf | read; `docs/gaps/apstats.md` |
| Macroeconomics | Effective Fall 2026, https://apcentral.collegeboard.org/media/pdf/ap-macroeconomics-course-and-exam-description.pdf | read; `dec16-econ.md` |
| Microeconomics | Effective Fall 2026, https://apcentral.collegeboard.org/media/pdf/ap-microeconomics-course-and-exam-description.pdf | read; `dec16-econ.md` |
| CS Principles | Effective Fall 2023, still in force for 2026-27; a redesign starts in fall 2027, https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-course-and-exam-description.pdf and https://apcentral.collegeboard.org/courses/ap-computer-science-principles/redesign | read; `dec16-csp-lit-terms.md` |

## Statistics

| What the screens say | Course description | Basis |
|---|---|---|
| Nothing on combining random variables, the geometric distribution as a topic, goodness of fit, influential points or inference for slopes. One key point names “tries until the first success” only as a setting that is not binomial | removed topics, revisions page https://apcentral.collegeboard.org/courses/ap-statistics/future-revisions | read: the CED has none of them; `docs/gaps/apstats.md` |
| Independence: one population, two variables. Homogeneity: separate random samples, or a randomized experiment | 3.14.B.1, 3.14.B.3, 3.14.D.1.i | read: pp. 110 and 111 |
| H₀ of the two chi-square tests | 3.14.C.1, 3.14.C.2 | read: p. 111 |
| “All are at least 5” for expected counts | 3.14.D.1.iii is worded “greater than 5”; elsewhere the same document says “at least 5” | read: "greater than 5" in 3.14.D.1.iii, p. 111; "at least 5" in the advice for the exam, p. 82. The smallest expected count in the example is 20 |
| Pairs are treated as one sample of differences | 4.2.B.2 | read: p. 124 |
| Conditions for t: random; 10% of the population; no strong skewness or outliers, or n of at least 30 | 4.2.C.1.iii | read: p. 124, n ≥ 30 included; p. 129 for the test |
| Large counts of at least 10; the pooled proportion is used in the test and in checking its conditions | Unit 3; 2024 Chief Reader Report https://apcentral.collegeboard.org/media/pdf/ap24-cr-report-statistics.pdf | read: pp. 88, 93 and 107; report 2024, pp. 2 to 4 |
| Power rises with n, α and distance from p₀; P(Type I) = α | 3.8 | read: p. 99, 3.8.C; P(Type I) = α, p. 98 |
| r has no units and lies between −1 and 1 | 5.2 | read: p. 150 |
| Residual = observed − predicted; residual plots; the line passes through the point of means; b = r·s_y/s_x | 5.4, 5.5 | read: pp. 152 and 153. The point of means is 5.5.A.1. **The slope formula is not in the course**: slope, intercept and r come from technology. The screen now uses the point of means only |
| Random assignment supports cause; random selection supports generalizing | 1.13 | read: 1.13; `docs/gaps/apstats.md` (G4) |

Critical values and tail areas printed in the problems (1.96, 2.030 with 35 df, 1.711 with 24 df, 3.84 with
1 df, P(Z < −2.5)) are computed in the test.

## Macroeconomics

| What the screens say | Course description | Basis |
|---|---|---|
| Three effects behind the slope of AD: wealth, interest rate, exchange rate | 3.1 MOD-2.A.2 | `dec16-econ.md` |
| Spending and tax multipliers from the MPC | 3.2 MOD-2.B | `dec16-econ.md`; computed round by round |
| Automatic stabilizers are part of fiscal policy | 3.8, 3.9 | `dec16-econ.md` |
| Borrowing raises the real interest rate and crowds out private investment | 5.5 | read: p. 97 |
| Maximum money creation = excess reserves × 1 ÷ required reserve ratio | 4.4 POL-2.A | `dec16-econ.md`; computed loan by loan |
| Limited reserves: open market operations move the rate. Ample reserves: administered rates do, and changes in the money supply do not | 4.6 POL-1.D | read: p. 83, POL-1.D.6 |
| Reserve demand flat at the discount rate and at the interest paid on reserves | the shape used by the course's own questions (`ag_reserves`); the shape in the appendix was not seen | read: the graph on p. 172 is flat, falls, and is flat again; axes "Policy Rate" and "Quantity of Reserves" |
| Demand shocks move along the SRPC, supply shocks shift it; long-run equilibrium where SRPC and LRPC cross; LRPC vertical at the natural rate | 5.2 MOD-3.A | read: pp. 93 and 94 (3.A.3, 3.A.4, 3.B.1, 3.B.2) |
| Current account: goods, services, income, transfers. Funds flow to the higher real interest rate | 6.1, 6.6 | read; `dec16-econ.md` |
| M2 = M1 plus less liquid assets such as small time deposits; monetary base = currency + reserves | 4.3 MEA-3.C; H.6 release | `dec16-econ.md` |

The U.S. and Canadian dollar rates in the trade example are invented and given as the terms of a problem.

## Microeconomics

| What the screens say | Course description | Basis |
|---|---|---|
| Monopoly: MR = MC, price above MC, deadweight loss | Unit 4 | read: p. 77, PRD-3.B.6 |
| Single employer: hire while MRP is above MFC, and MFC is above the wage | Unit 5 | read: Unit 5; the graph is on p. 171 |
| A tax on each unit changes the price paid, the price kept, quantity, surplus, deadweight loss | 2.8, 2.9 | read: p. 102, POL-4.A.1; a lump-sum tax changes fixed cost only, POL-4.A.2 |
| Tariffs and quotas are in the course | 2.9 | read: p. 56 (quotas are not graphed) |
| Firms run in the short run, and enter or leave in the long run, by comparing price with AVC and ATC; constant-cost industries | 3.6, 3.7 | read: p. 69, PRD-3.A.6 to 3.A.8 (constant-, increasing- and decreasing-cost industries) |
| Lorenz curves are read, not drawn, and the Gini coefficient is not calculated | Unit 6 | read: p. 104, POL-5.A.2 and its exclusion |
| Everything else (utility per dollar, returns to scale, natural monopoly pricing, rival and excludable goods, types of tax) follows the definitions in `micro_gen.py`, which were checked in December | | `dec16-econ.md` |

## Computer Science Principles

| What the screens say | Course description | Basis |
|---|---|---|
| REPEAT UNTIL repeats until its condition is true; lists start at index 1; RETURN ends the procedure and sends control back at once | reference sheet https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-exam-reference-sheet.pdf; AAP-3 | read: sheet pp. 3 and 5 |
| INSERT, REMOVE, APPEND, LENGTH, RANDOM with both ends included; a robot that cannot move stays and the program ends | reference sheet | read: sheet pp. 1, 4 and 5 |
| Four kinds of error; test boundary values | CRD-2.I, CRD-2.J | `dec16-csp-lit-terms.md` |
| Parallel time = the sequential part + the longest parallel part; speedup = sequential ÷ parallel; adding processors is limited by the sequential part | CSN-2.A, CSN-2.B | read: CED pp. 107 and 108 |
| Redundancy: more than one path; fault tolerance: the system goes on working | CSN-1.E | read: CED pp. 105 and 106 |
| Lossless and lossy compression, roundoff, overflow, sampling | DAT-1.B, DAT-1.D | `dec16-csp-lit-terms.md` |
| Public and symmetric keys, certificate authorities, multifactor authentication, phishing, keylogging, rogue access points | IOC-2.B, IOC-2.C | `dec16-csp-lit-terms.md` |
| Creative Commons, open source, open access, computing bias, digital divide | IOC-1 | `dec16-csp-lit-terms.md` |

## Real-world claims

None. Every person, town, firm, country and set of data is invented and given as a problem. The one passage
(sensors in trash bins) was written for this module. Nothing is copied from an exam, a scoring guideline or a
textbook.
