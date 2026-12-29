# What has been reviewed, and how

Written by `python3 tools/review_log.py report`; do not edit it by hand. The log is in `content/reviews/log/`, one
line a piece of content, with the pages that were read. `tools/review_log.py --help` explains the words used here.

A *piece* is a row of facts, a text with its questions, a computed question type, a lesson or a free-response task;
every question is made from one or more of them. A review holds for the exact text it was made on and lapses when the
text changes. Where the last column of facts says *memory*, nothing was looked up: that is the list to work through
next (`review_log.py todo --exam X --basis memory`).

| Exam | Questions | Pieces | Reviewed | Answers: worked out | from the passage | from a source | from memory | Facts: read on a page | search summary | memory | none stated | Open |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| act | 24,840 | 732 | 100% | 450 | 265 | 17 | 0 | 176 | 146 | 0 | 410 | 0 |
| apbio | 1,403 | 288 | 100% | 99 | 0 | 189 | 0 | 277 | 4 | 0 | 7 | 0 |
| apcalcab | 2,153 | 176 | 100% | 152 | 18 | 6 | 0 | 11 | 0 | 0 | 165 | 0 |
| apcalcbc | 2,820 | 228 | 100% | 197 | 21 | 10 | 0 | 15 | 0 | 0 | 213 | 0 |
| apchem | 2,102 | 231 | 100% | 179 | 9 | 43 | 0 | 117 | 3 | 0 | 111 | 0 |
| apcsp | 1,358 | 340 | 100% | 74 | 16 | 250 | 0 | 292 | 0 | 0 | 48 | 0 |
| apes | 1,200 | 392 | 100% | 90 | 13 | 289 | 0 | 346 | 6 | 0 | 40 | 0 |
| apeuro | 1,035 | 247 | 100% | 3 | 22 | 222 | 0 | 227 | 16 | 0 | 4 | 0 |
| apgov | 1,286 | 407 | 100% | 27 | 0 | 380 | 0 | 267 | 6 | 0 | 134 | 0 |
| aphug | 1,401 | 333 | 100% | 40 | 40 | 253 | 0 | 286 | 22 | 0 | 25 | 0 |
| aplang | 684 | 98 | 100% | 6 | 56 | 36 | 0 | 60 | 13 | 0 | 25 | 0 |
| aplit | 1,104 | 137 | 100% | 6 | 74 | 57 | 0 | 122 | 4 | 0 | 11 | 0 |
| apmacro | 1,180 | 281 | 100% | 69 | 0 | 212 | 0 | 270 | 2 | 0 | 9 | 0 |
| apmicro | 1,209 | 264 | 100% | 73 | 0 | 191 | 0 | 201 | 3 | 0 | 60 | 0 |
| apphysics1 | 1,967 | 236 | 100% | 177 | 0 | 59 | 0 | 86 | 0 | 0 | 150 | 0 |
| apprecalc | 1,965 | 193 | 100% | 193 | 0 | 0 | 0 | 3 | 0 | 0 | 190 | 0 |
| appsych | 1,631 | 502 | 100% | 32 | 40 | 430 | 0 | 489 | 7 | 0 | 6 | 0 |
| apstats | 1,777 | 225 | 100% | 160 | 1 | 64 | 0 | 81 | 3 | 0 | 141 | 0 |
| apush | 1,374 | 309 | 100% | 8 | 76 | 225 | 0 | 287 | 18 | 0 | 4 | 0 |
| apworld | 1,369 | 296 | 100% | 1 | 122 | 173 | 0 | 292 | 4 | 0 | 0 | 0 |
| psat | 7,316 | 733 | 100% | 439 | 287 | 7 | 0 | 167 | 41 | 0 | 525 | 0 |
| psat89 | 6,497 | 605 | 100% | 330 | 268 | 7 | 0 | 139 | 46 | 0 | 420 | 0 |
| sat | 33,389 | 868 | 100% | 479 | 381 | 8 | 0 | 238 | 54 | 0 | 576 | 0 |

## Official topics

| Exam | Topics on the official list | Not for multiple choice | Fewest questions on a topic |
|---|---:|---:|---:|
| act-english-reading | 66 | 1 | 4 |
| act-math | 48 | 0 | 20 |
| act-science | 26 | 0 | 6 |
| apbio | 60 | 0 | 6 |
| apcalcab | 81 | 0 | 6 |
| apcalcbc | 111 | 0 | 6 |
| apchem | 91 | 0 | 6 |
| apcsp | 35 | 0 | 10 |
| apes | 102 | 0 | 5 |
| apeuro | 88 | 0 | 6 |
| apgov | 60 | 0 | 6 |
| aphug | 68 | 0 | 6 |
| aplang | 22 | 0 | 7 |
| aplit | 31 | 3 | 8 |
| apmacro | 42 | 0 | 10 |
| apmicro | 36 | 0 | 5 |
| apphysics1 | 43 | 0 | 7 |
| apprecalc | 58 | 14 | 13 |
| appsych | 44 | 0 | 6 |
| apstats | 55 | 0 | 8 |
| apush | 105 | 0 | 6 |
| apworld | 71 | 0 | 6 |
| psat-math | 96 | 0 | 4 |
| psat-rw | 19 | 0 | 23 |
| psat89-math | 71 | 0 | 4 |
| psat89-rw | 19 | 0 | 19 |
| sat-math | 112 | 0 | 15 |
| sat-rw | 19 | 0 | 21 |
