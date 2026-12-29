# AP Computer Science Principles, round v3.21 (28 December 2026)

Which framework applies: the *Course and Exam Description*, V.1, effective Fall 2023. The exam page gives 14 May 2027 and the
present format (70 questions in 120 minutes: 57 single, 5 on one passage, 8 with two answers; Create task by 30 April). The
redesign page says the new course is "effective in fall 2027" and that "these changes do not impact 2026-27". Opened 28 December:

- https://apcentral.collegeboard.org/media/pdf/ap-computer-science-principles-course-and-exam-description.pdf (CED; framework pages 32 to 125 read whole)
- https://apcentral.collegeboard.org/courses/ap-computer-science-principles/exam
- https://apcentral.collegeboard.org/courses/ap-computer-science-principles/redesign

The rows of the concept tables were checked against the CED in December (`dec16-csp-lit-terms.md`, section 2, statement by statement). This
round read all 136 rows again beside the CED text, and opened a page for the terms that the CED uses without defining them.

## Terms the CED does not define, and facts inside situations

| Term or claim | Page opened | What it says |
|---|---|---|
| pixel, the smallest element of an image | https://en.wikipedia.org/wiki/Pixel | "the smallest addressable element of a raster image" |
| cookie: stored by the browser, keeps a shopping cart, remembers a login | https://en.wikipedia.org/wiki/HTTP_cookie | a small block of data created by a server and placed on the user's device by the browser; items in a shopping cart; logging in |
| digital footprint | https://en.wikipedia.org/wiki/Digital_footprint | a person's "unique set of traceable digital activities" |
| user interface | https://en.wikipedia.org/wiki/User_interface | where interactions between humans and machines occur, input one way and feedback the other |
| pair programming: one writes, one reviews, they switch | https://en.wikipedia.org/wiki/Pair_programming | driver and observer at one workstation; "the two programmers switch roles often" |
| data set | https://en.wikipedia.org/wiki/Data_set | a collection of data; for a table, columns are variables and rows are members |
| initialization | https://en.wikipedia.org/wiki/Initialization_(computer_programming) | the assignment of an initial value to a variable |
| copyright | https://en.wikipedia.org/wiki/Copyright | the exclusive legal right to copy, distribute, adapt, display and perform a creative work |
| Creative Commons: public licenses, conditions chosen by the creator | https://en.wikipedia.org/wiki/Creative_Commons_license | public copyright licenses used when an author wants to give others the right to share, use and build on the work |
| rogue access point, also one plugged in by an employee | https://en.wikipedia.org/wiki/Rogue_access_point | a wireless access point on a secure network without authorization, "whether added by a well-meaning employee or by a malicious attacker" |
| a router is a computer that forwards packets | https://en.wikipedia.org/wiki/Router_(computing) | "a computer and networking device that forwards data packets between computer networks" |
| HTTP carries the pages of the Web | https://en.wikipedia.org/wiki/HTTP | "the foundation of data communication for the World Wide Web" |
| a name is looked up and turned into a numeric address (HTTP near miss) | https://en.wikipedia.org/wiki/Domain_Name_System | resolves readable names into IP addresses |
| TCP orders packets and has lost ones sent again | https://en.wikipedia.org/wiki/Transmission_Control_Protocol | detects lost and out-of-order packets, requests re-transmission, rearranges data |
| UDP does not wait for lost packets; used for calls | https://en.wikipedia.org/wiki/User_Datagram_Protocol | time-sensitive applications use it "because dropping packets is preferable to waiting for packets delayed due to retransmission" |
| halting problem; a tool may still answer many cases | https://en.wikipedia.org/wiki/Halting_problem | Turing proved it undecidable; programs exist that prove halting for certain programs |
| 44,100 samples a second | https://en.wikipedia.org/wiki/44,100_Hz | analog sound is commonly captured at 44,100 samples per second |
| a counter of 8 bits wraps after 255, one of 16 bits after 65,535 | https://en.wikipedia.org/wiki/Integer_overflow | wrapping; the ranges of 8-bit and 16-bit integers |
| roundoff | https://en.wikipedia.org/wiki/Round-off_error | inexactness in the representation of real numbers |
| zip files lossless; music files lossy | https://en.wikipedia.org/wiki/Lossless_compression, https://en.wikipedia.org/wiki/Lossy_compression | lossless compression "is used in the ZIP file format"; lossy compression is used for audio, video and images |

Worked out by code in `tools/tests/test_csp_programs.py`: 2^21 is just above 2 million (a binary search looks at 21 items at most); 40 stops have so many
orders that a billion checks a second would take longer than the age of Earth; 01000001 is 65, the code for A.

## What was wrong

- **Second right answer.** `random_values` (hard) could draw "win 25% of the time" with both RANDOM(1, 4) ≤ 1 and RANDOM(1, 4) = 1 among the
  options. None had shipped. Now the number that passes is at least 2.
- **Answer visible without reading.** `cp_robot_fix`: at medium the right repair was always the one option that replaced a turn, at easy never.
  `speedup` (easy): the right answer was always the largest. `cp_list`: the length asked for was always 5. A made-up option was nearly always the
  answer plus 1, so in the pair of neighbors the lower one was right in about 7 of 10 questions of several types.
- **Impossible options.** 1011112 among binary numbers; 5 and 6 as "elements" of a list that holds neither.
- **Wrong note or explanation.** `cp_assign` (hard) explained q + r + 1 as r and q exchanged; `cp_loop` (hard) named an "extra line" in programs without one;
  `cp_binary` and `cp_search` said "follow the program" where there was none; `random_values` said "x is 5 times a whole number" when x is the number.
- Notes that said nothing ("The passage does not support that", 90 times; "At least one of those two pairings is wrong"; one note for all
  options of `cp_bool`) now give the reason for that option.

Not checked: how the drawn networks and the longer listings look on a phone.

## Second reading, by blind-a (29 December 2026)

All 159 new pieces were answered from the question alone, programs traced by hand; the keys held. The essential knowledge of every topic was read
again beside the questions and cards. Two statements were brought to the course description: a rogue access point is one that nobody
authorized (IOC-2.C.4), not any false network; and a phone that fetches email, not a weather app, is the example of the Internet without
the Web, because such apps usually use the Web's protocol (CSN-1.D.2). Pages opened again: TCP, UDP, Halting problem, Pair programming, Creative Commons
license, Rogue access point.
