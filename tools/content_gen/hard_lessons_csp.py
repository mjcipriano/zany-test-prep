"""Teaching screens for the hard tier of AP Computer Science Principles. See hard_lessons.py,
and hard_lessons_stats.py for how a skill's screens are laid out.

Programs are in the exam's reference-sheet pseudocode, one statement to a line, after a blank
line in the screen's body. tools/tests/test_hard_lessons_data.py runs every one of them.
Sources: docs/fact-checks/v320-hl-data.md.
"""
from __future__ import annotations

from .hard_lessons import screen


def steps(*lines):
    return "\n".join(lines)


def program(intro, *lines):
    return intro + "\n\n" + "\n".join(lines)


HARD = {
    # ------------------------------------------------- Big Idea 1: Creative Development
    "csp_development": [
        screen("Plan: find the input where the two differ",
               "To show that a program is wrong you need one input where what it does differs from what it should do. "
               "Write two columns, “should” and “does,” and fill them in for a few values. An input for which the "
               "columns agree says nothing about the error, even if the error is there.",
               ["A condition with < or ≤: try the boundary value itself.",
                "AND written where OR is meant, or the reverse: try a value that passes exactly one of the two tests.",
                "A search for the largest that starts at 0: try a list with only negative numbers.",
                "Trap: do not ask which input looks odd. Ask which one gets the wrong answer."]),
        screen("Worked example: which test shows the error?",
               program("Riders must be at least 48 and at most 80 inches tall. Which of the heights 40, 48, 60 and 80 "
                       "shows that this program is wrong?",
                       "IF((h > 48) AND (h ≤ 80))", "{", "   DISPLAY(\"ride\")", "}", "ELSE", "{", "   DISPLAY(\"wait\")",
                       "}"),
               ["Turn the words into conditions: h ≥ 48 and h ≤ 80.",
                "Two of the four heights are boundaries. Expect one of those to matter."],
               steps("1. Should: 40 wait, 48 ride, 60 ride, 80 ride.",
                     "2. Does: 40 > 48 is false, so wait. 60 passes both tests, so ride. 80 passes both, so ride.",
                     "3. 48 > 48 is false, so the program displays “wait” for 48. It should display “ride.”",
                     "4. 48 shows the error. The first test should be h ≥ 48.",
                     "Check: with h ≥ 48 the program displays “ride” for 48, and the other three do not change.")),
        screen("Which kind of error is it?",
               "Ask when the trouble shows: before the program can run, in the middle of a run, or only in the answer. "
               "Then look for one special case: a number too large to be stored.",
               ["It breaks the rules of the language and cannot run: syntax error.",
                "It starts, then stops, for example by asking for item 6 of a list of 5: run-time error.",
                "It runs to the end and gives a wrong result: logic error.",
                "A number needs more bits than were set aside for it: overflow error."]),
    ],
    # ------------------------------------------------- Big Idea 2: Data
    "csp_binary": [
        screen("Plan: put the number between powers of 2",
               "Write the powers of 2 in a row: 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024. With n bits there are 2^n "
               "patterns. To find how many bits a set of codes needs, find the first power that is at least as large as "
               "the number of codes, and count its place in the row.",
               ["n bits hold the whole numbers 0 to 2^n − 1. The largest number is one less than the count.",
                "One more bit doubles the number of patterns. Two more multiply it by 4.",
                "Codes still free = 2^n − codes in use.",
                "Trap: 8 codes fit in 3 bits, but 9 codes need 4. Check the exact power of 2."]),
        screen("Worked example: codes for a library",
               "A library gives each of its 900 members a different binary code and uses as few bits as it can. How many "
               "bits does each code have? How many more members can join before the codes get longer? How many bits are "
               "needed if the number of members doubles?",
               ["Asked first: the smallest n with 2^n at least 900.",
                "“How many more” is a subtraction from 2^n."],
               steps("1. 2^9 = 512 is too few, and 2^10 = 1,024 is enough: 10 bits.",
                     "2. Room left: 1,024 − 900 = 124 members.",
                     "3. Doubled: 1,800 members. 2^10 is too few, and 2^11 = 2,048 is enough: 11 bits.",
                     "4. So doubling the members added 1 bit. It did not double the bits.",
                     "Check: 2,048 is 2 × 1,024, so one more bit gives room for twice as many codes.")),
        screen("What gets lost?",
               "Compression, sampling and number errors all ask the same thing: when the data is stored, does something "
               "go missing, and can it be brought back?",
               ["Lossless compression: every bit comes back. Needed for text and for programs.",
                "Lossy compression: usually smaller still, but some data is gone for good. Used for photos and music.",
                "Sampling: an analog signal is measured at intervals. What happens between two samples is not stored.",
                "Roundoff: a real number does not fit exactly. Overflow: a whole number is too large."]),
    ],
    "csp_data": [
        screen("Plan: what was done to the rows?",
               "Before you name an operation, picture the table. Were some rows kept and others dropped? Was a bad entry "
               "repaired? Was the same change made to every value? Was something drawn? Each has its own name, and the "
               "wrong choices are usually the names of the other three.",
               ["Filtering keeps some rows and changes none. Cleaning repairs or removes bad entries.",
                "Transformation makes the same change to every value, such as minutes into hours.",
                "Metadata describes the data (date, size, author). Changing it leaves the data as it was.",
                "Trap: a correlation shows two things moving together. It does not show that one causes the other."]),
        screen("Worked example: from raw rows to an answer",
               "A sheet holds 1,200 bike trips, with the minutes and the type of rider for each. In 40 rows the minutes "
               "are negative. A student wants the mean length, in hours, of trips by members. After the bad rows are "
               "gone, 870 trips are by members, and they last 26,100 minutes in all.",
               ["The question names a group (members) and a unit (hours). Each one needs a step.",
                "Bad entries come out first, or they spoil every later step."],
               steps("1. Clean: remove the 40 bad rows. 1,200 − 40 = 1,160 are left.",
                     "2. Filter: keep the members' trips, 870 rows.",
                     "3. Transform: divide the minutes by 60. 26,100 ÷ 60 = 435 hours.",
                     "4. Combine: 435 ÷ 870 = 0.5 hour.",
                     "Check: 0.5 hour is 30 minutes, and 870 × 30 = 26,100.")),
        screen("Who is in the data, and who sent it?",
               "Some hard questions are about where data came from. More rows help only if the rows come from everyone "
               "the question is about.",
               ["Data bias: the way data was collected leaves some people out or counts them too often.",
                "Adding more data from the same source keeps the same bias.",
                "Crowdsourcing: input from many people, usually online. Citizen science: the public helps with research.",
                "Scalability: the system still works well when the data or the users grow."]),
    ],
    # ------------------------------------------------- Big Idea 3: Algorithms and Programming
    "csp_programming": [
        screen("Plan: a column for every variable",
               "Draw a table with one column for each variable and a new row for each line that runs. Work out the whole "
               "right side with the values in the last row. Then change only the variable on the left of the arrow. For a "
               "chance, list the equally likely values and count the ones that pass.",
               ["MOD gives the remainder: 17 MOD 5 is 2, and 3 MOD 5 is 3.",
                "n MOD 10 is the last digit of n, and (n − n MOD 10) / 10 is n without its last digit.",
                "RANDOM(a, b) includes both ends: b − a + 1 values, all equally likely.",
                "Trap: after x ← y, a later change to y does not change x."]),
        screen("Worked example: three digits",
               program("What does the program display?",
                       "n ← 358", "a ← n MOD 10", "n ← (n − a) / 10", "b ← n MOD 10", "n ← (n − b) / 10",
                       "DISPLAY(100 * a + 10 * b + n)"),
               ["Three columns: n, a and b. n changes twice.",
                "Lines 2 and 3 are repeated with b, so expect the same thing to happen to the next digit."],
               steps("1. a ← 358 MOD 10 = 8.",
                     "2. n ← (358 − 8) / 10 = 35.",
                     "3. b ← 35 MOD 10 = 5, and n ← (35 − 5) / 10 = 3.",
                     "4. 100 * 8 + 10 * 5 + 3 = 853.",
                     "Check: 853 is 358 with its digits in reverse order, so each digit was used once.")),
        screen("Building a chance out of RANDOM",
               "To make something happen a set percent of the time, turn the percent into a fraction, use the bottom as "
               "the number of values, and let the top be how many of them pass.",
               ["RANDOM(1, 5) ≤ 2 is true for 1 and 2: 2 of 5 values, or 40% of the time.",
                "RANDOM(0, 5) has 6 values, because 0 counts. The same test is then true for 3 of 6.",
                "RANDOM(1, 5) < 2 is true for 1 alone: 20%. Check < and ≤ by listing the values."]),
    ],
    "csp_tracing": [
        screen("Plan: values first, then true or false",
               "Keep the table of variables beside the code. At a condition, put in the values, turn each comparison into "
               "true or false, and only then use AND, OR and NOT, from the inner parentheses out. A second IF tests "
               "the values that the first one left behind.",
               ["REPEAT UNTIL tests before each pass. If the condition is true at the start, the body never runs.",
                "Count the changes, not the values: 40, 20, 10, 5 is four values but three halvings.",
                "NOT in front of parentheses turns AND into OR, OR into AND, and reverses each part.",
                "Trap: an ELSE belongs to the IF just above it. Two IFs in a row can both run."]),
        screen("Worked example: a loop with a choice inside",
               program("What does the program display?",
                       "x ← 27", "count ← 0", "REPEAT UNTIL(x < 5)", "{", "   IF(x MOD 2 = 1)", "   {",
                       "      x ← x − 3", "   }", "   ELSE", "   {", "      x ← x / 2", "   }",
                       "   count ← count + 1", "}", "DISPLAY(count + x)"),
               ["Two columns: x and count. Each pass makes one row.",
                "Test x < 5 before every pass, with the newest x."],
               steps("1. x = 27, not below 5. 27 is odd: x becomes 24, count 1.",
                     "2. 24 is even: x becomes 12, count 2.",
                     "3. 12 is even: x becomes 6, count 3.",
                     "4. 6 is not below 5. It is even: x becomes 3, count 4.",
                     "5. 3 < 5 is true, so the loop ends. 4 + 3 = 7 is displayed.",
                     "Check: x went 27, 24, 12, 6, 3. That is four changes, and count is 4.")),
    ],
    "csp_control": [
        screen("Plan: say what stays true after each pass",
               "When a condition is missing, put into words what a variable should hold after every pass, such as “best is "
               "the largest number seen so far.” Choose the condition that keeps the sentence true. Then test your "
               "choice on a short list that contains a tie.",
               ["Largest so far: replace best when item > best. Smallest so far: when item < best.",
                "Position wanted: compare the values, list[i] with list[place], and then store i.",
                "Infinite loop: nothing in the body moves the tested value toward the stopping condition.",
                "Trap: REPEAT UNTIL goes on while its condition is false, and stops when it is true."]),
        screen("Worked example: counting the rises",
               program("The program should display how many numbers in temps are greater than the number just before them. "
                       "What condition is missing?",
                       "prev ← temps[1]", "count ← 0", "FOR EACH item IN temps", "{", "   IF(<MISSING CONDITION>)",
                       "   {", "      count ← count + 1", "   }", "   prev ← item", "}", "DISPLAY(count)"),
               ["In words: at the IF, prev holds the number just before item.",
                "On the first pass, item and prev are the same number. That must not count."],
               steps("1. count must grow when item is greater than the one before: item > prev.",
                     "2. Test it on [4, 7, 7, 9, 2]. prev is 4, 4, 7, 7, 9 on the five passes.",
                     "3. item > prev is true for the first 7 and for 9. The program displays 2.",
                     "4. Try item ≥ prev: it also counts the 4 and the second 7, and displays 4.",
                     "Check: the list goes up twice, from 4 to 7 and from 7 to 9, so 2 is right.")),
        screen("Naming what you see in the code",
               "In the naming questions, find the one feature that decides. How often do the lines run, and what decides "
               "that? Is a symbol comparing two values, or joining two conditions?",
               ["Runs a set number of times: counted loop. Runs until a test is true: condition-controlled loop.",
                "Runs once or not at all: conditional statement (selection).",
                "Compares two values (=, <, ≥): relational operator. Joins or reverses conditions: logical operator.",
                "An IF inside another IF is nested: the inner one is tested only when the outer one lets it."]),
    ],
    "csp_lists": [
        screen("Plan: rewrite the list after every change",
               "Keep the list on paper, with its positions numbered from 1. Write it out again after each INSERT, REMOVE "
               "or APPEND, since later values may have moved to new positions. When a procedure is called, first write "
               "down which value each parameter receives.",
               ["INSERT(aList, i, value): the new value is at i, and the old one at i and all after it move right.",
                "REMOVE(aList, i): the values after i move left, and the list is one shorter.",
                "aList[i] ← value replaces one value. The length stays the same.",
                "Trap: an index read off the old list is wrong once something is inserted or removed before it."]),
        screen("Worked example: four changes to a list",
               program("What does the program display?",
                       "nums ← [6, 2, 9]", "APPEND(nums, 4)", "INSERT(nums, 2, 7)", "REMOVE(nums, 4)",
                       "nums[1] ← nums[2] + nums[4]", "DISPLAY(nums[1] * LENGTH(nums))"),
               ["Write one new version of the list for each line.",
                "In REMOVE(nums, 4) the 4 is a position. The value 4 is somewhere else."],
               steps("1. APPEND: [6, 2, 9, 4].",
                     "2. INSERT 7 at position 2: [6, 7, 2, 9, 4].",
                     "3. REMOVE position 4, which holds 9: [6, 7, 2, 4].",
                     "4. nums[1] ← 7 + 4 = 11: [11, 7, 2, 4].",
                     "5. LENGTH is 4, so 11 * 4 = 44 is displayed.",
                     "Check: the list began with 3 values, gained 2 and lost 1. 3 + 2 − 1 = 4.")),
        screen("Words for procedures",
               "The naming questions give a scene with a procedure in it. Decide whether it is about writing a procedure, "
               "calling one, or using one that somebody else wrote.",
               ["Parameter: the name in the definition. Argument: the value in the call.",
                "Procedural abstraction: use a procedure by what it does, without knowing how it does it.",
                "Modularity: a program is divided into separate subprograms.",
                "Library: procedures that others wrote. API: the description of how to use them."]),
    ],
    "csp_procedures": [
        screen("Plan: one small table for each call",
               "Treat every call as a little program of its own. Write the parameters, fill in the values from the call in "
               "order, run the body, and put the returned value in place of the call. A second call starts again from the "
               "first line. Nothing is left over from the first call.",
               ["Match by position: in gap(y, x) the first parameter receives the value of y.",
                "RETURN ends the procedure at once, even in the middle of a loop.",
                "Look at the value set before the loop. If nothing in the list replaces it, it is the answer.",
                "A call inside a call, f(f(x)): work out the inner one first."]),
        screen("Worked example: two calls, two endings",
               program("What does the program display?",
                       "PROCEDURE first(list, k)", "{", "   FOR EACH n IN list", "   {", "      IF(n MOD k = 0)", "      {",
                       "         RETURN(n)", "      }", "   }", "   RETURN(0)", "}",
                       "a ← first([14, 9, 20, 15], 5)", "b ← first([8, 11], 3)", "DISPLAY(a + b)"),
               ["In words: the procedure returns the first number in the list that k divides, or 0.",
                "Do the calls one at a time. The second knows nothing of the first."],
               steps("1. First call: list is [14, 9, 20, 15] and k is 5.",
                     "2. 14 MOD 5 = 4, 9 MOD 5 = 4, 20 MOD 5 = 0. RETURN(20) ends the call, and 15 is never tested.",
                     "3. Second call: list is [8, 11] and k is 3. 8 MOD 3 = 2 and 11 MOD 3 = 2, so the loop ends and "
                     "RETURN(0) runs.",
                     "4. a is 20 and b is 0, so 20 + 0 = 20 is displayed.",
                     "Check: 15 is divisible by 5 too, but it comes after 20.")),
    ],
    "csp_algorithms": [
        screen("Plan: count the work, then let it grow",
               "To compare two methods, count how often their steps run, not the seconds on one computer. Then ask what "
               "happens to that count when the input doubles. For a search, ask first whether the list is sorted.",
               ["Binary search, worst case: 1,000 sorted items take at most 10 looks, because 2^10 is 1,024.",
                "One loop over n items runs n times. A loop inside it, over the same items, makes n × n.",
                "Twice the input: n steps double, and n × n steps become 4 times as many. With 2^n steps, one more item is enough to double them.",
                "Trap: a binary search of a list that is not sorted can miss an item that is there."]),
        screen("Worked example: the list grows",
               "A store keeps a sorted list of 2,000 product codes. In the worst case, how many codes does a linear search "
               "check, and how many does a binary search? The list grows to 8,000 codes. What happens to each number?",
               ["“Worst case” for a linear search: the code is last, or it is not there.",
                "For the binary search, find the power of 2 that is just above the length of the list."],
               steps("1. Linear search: all 2,000 codes.",
                     "2. Binary search: 2^10 = 1,024 is below 2,000, and 2^11 = 2,048 is above it. At most 11 codes.",
                     "3. The new list is 4 times as long. Linear search: 4 × 2,000 = 8,000 codes.",
                     "4. Two doublings add only 2 checks to the binary search: 11 + 2 = 13 codes.",
                     "Check: 2^13 = 8,192 is above 8,000, and 2^12 = 4,096 is not.")),
        screen("What kind of problem is it?",
               "Ask what the answer looks like, and whether a method can always find it. Be careful with the last two "
               "points: slow and impossible are different things.",
               ["Answer is yes or no: decision problem. Answer is the best of many: optimization problem.",
                "Time grows like n or n squared: reasonable. Time doubles with each new item: unreasonable.",
                "Too slow to solve exactly: use a heuristic, which finds an answer that is good enough.",
                "Undecidable: no method gives the right yes or no for every input, however long it runs."]),
    ],
    "csp_robot": [
        screen("Plan: write the square and the direction",
               "After every command, write two things: the square (row, column) and the way the robot faces. A turn changes "
               "only the direction, and a move changes only the square. In a loop, test the condition again on each pass, "
               "from the square where the robot is now.",
               ["Left and right are the robot's own. When it faces down, its left is on your right.",
                "Clockwise: up, right, down, left. ROTATE_RIGHT goes one step on, ROTATE_LEFT one step back.",
                "To repair a program, draw a path that reaches the goal, then compare it with the code part by part.",
                "Trap: a move into a blocked square or off the grid ends the program. Later lines do not run."]),
        screen("Worked example: stop at the wall, then turn",
               program("A grid has 4 rows, numbered from the top, and 5 columns, numbered from the left. Only row 2, column 4 "
                       "is blocked. The robot is in row 2, column 1, facing right. Where does it end?",
                       "REPEAT UNTIL(NOT CAN_MOVE(forward))", "{", "   MOVE_FORWARD()", "}",
                       "ROTATE_RIGHT()", "MOVE_FORWARD()", "MOVE_FORWARD()", "ROTATE_LEFT()", "MOVE_FORWARD()"),
               ["Sketch the grid and mark the blocked square.",
                "The loop stops because of the blocked square, not at the edge."],
               steps("1. The robot moves to column 2, then column 3. Column 4 is blocked, so the loop ends in row 2, "
                     "column 3.",
                     "2. ROTATE_RIGHT: from facing right to facing down.",
                     "3. Two moves down: row 4, column 3.",
                     "4. ROTATE_LEFT: from facing down to facing right. One move: row 4, column 4.",
                     "Check: it made 2 + 2 + 1 = 5 moves. From row 2, column 1 to row 4, column 4 is 2 down and 3 right, "
                     "also 5.")),
    ],
    # ------------------------------------------------- Big Idea 4: Systems and Networks
    "csp_internet": [
        screen("Plan: a machine, a rule or a property?",
               "Sort the thing described before you name it. Is it a machine, a set of rules, the data being sent, or a "
               "word for how well the system works? Then separate it from its neighbors inside that group, which is where "
               "the wrong choices come from.",
               ["IP: addresses. TCP: packets in order, and lost ones sent again. HTTP: requests for web pages.",
                "The Internet is the network. The World Wide Web is the pages and files reached over it.",
                "Parallel: several processors share a task at one time. Distributed: many computers on a network do.",
                "Trap: redundancy is the spare part or path. Fault tolerance is that the system goes on working."]),
        screen("Worked example: how many links can fail?",
               "Five devices are joined by six links: P–Q, P–R, Q–S, R–S, R–T and S–T. Data can go either way along a "
               "link. What is the least number of links that must fail before P cannot reach T at all?",
               ["Draw the devices as dots and the links as lines.",
                "Try to break every path with one failure. If you cannot, try two."],
               steps("1. Paths from P to T include P–R–T and P–Q–S–T.",
                     "2. These two share no link, so when any 1 link fails, one of them still works.",
                     "3. P has only 2 links, P–Q and P–R. If both fail, P is cut off.",
                     "4. The answer is 2. The second path is redundancy, and it makes the network fault tolerant.",
                     "Check: T also has only 2 links, R–T and S–T, and losing those two cuts it off as well.")),
        screen("Worked example: two processors and a wait",
               "Step A takes 30 seconds and must finish before anything else can start. Steps B, C, D and E take 50, 40, "
               "30 and 20 seconds and do not depend on one another. There are two identical processors. What is the "
               "least time for all five steps, and what is the speedup?",
               ["A cannot be shared, so it goes in front.",
                "For the rest, look for the most even split into two loads."],
               steps("1. One processor: 30 + 50 + 40 + 30 + 20 = 170 seconds.",
                     "2. After A there are 140 seconds of work. The best split would be 70 and 70.",
                     "3. It can be done: B and E take 50 + 20 = 70, and C and D take 40 + 30 = 70.",
                     "4. Least time: 30 + 70 = 100 seconds. Speedup: 170 ÷ 100 = 1.7.",
                     "Check: even with four processors after A, B alone takes 50, so the time is at least 30 + 50 = 80.")),
    ],
    # ------------------------------------------------- Big Idea 5: Impact of Computing
    "csp_impact": [
        screen("Plan: intended? fair? allowed?",
               "For an effect, ask whether the makers meant it and who bears it. For something that was created, ask who "
               "owns it and what permission was given. Many wrong choices swap two neighbors: a bug for an unplanned "
               "effect, or free to read for free to change.",
               ["Unintended consequence: the program works as designed, and something unplanned follows from its use.",
                "Digital divide: unequal access to computing. Computing bias: unequal results from a program.",
                "Creative Commons: the creator keeps the copyright and says in advance what others may do.",
                "Trap: open source is code that anyone may change. Open access is research that anyone may read."]),
        screen("Worked example: is the program fair?",
               "A program marks students present from a photo of the class. It was trained on 900 photos of group A and "
               "100 of group B. In a trial it missed 18 of 600 students in group A and 24 of 200 in group B. Its makers "
               "were surprised. What is wrong, how large is it, and what would help?",
               ["The groups differ in size, so compare rates.",
                "Look back at the training data for a cause."],
               steps("1. Rates missed: 18 ÷ 600 = 3% in group A, and 24 ÷ 200 = 12% in group B.",
                     "2. Group B is missed 12 ÷ 3 = 4 times as often. That is computing bias.",
                     "3. Likely source: group B is only 100 of 1,000 training photos, or 10%.",
                     "4. Help: train on more photos of group B, and test each group separately.",
                     "Check: together it missed 42 of 800, about 5%. That one number hides the difference.")),
    ],
    "csp_safety": [
        screen("Plan: person, device or network?",
               "For an attack, ask how it gets in: by fooling a person, by running on the device, or by sitting on the "
               "network. For a defense, ask what it settles: who may log in, who can read a message, or who is at the "
               "other end. Then choose among the names in that group.",
               ["Fools a person: phishing. Records what is typed: keylogging. A false Wi-Fi point: rogue access point.",
                "Symmetric: one shared key locks and unlocks. Public key: one key locks, and a private one unlocks.",
                "Malware is any harmful program. A virus is malware that copies itself.",
                "Trap: two passwords are one kind of proof. Multifactor needs two kinds, such as a password and a phone."]),
        screen("Worked example: a secret over airport Wi-Fi",
               "Ana wants to send Ben a message that only he can read. They have never met to agree on a key, and Ana is "
               "on airport Wi-Fi that may be run by a thief. Which keys are used, by whom, and what does the thief see?",
               ["No shared secret, so symmetric encryption has nothing to start from.",
                "Two worries: who can read it, and whether the key is really Ben's."],
               steps("1. Ben has two keys. He publishes one and keeps the private one to himself.",
                     "2. Ana gets Ben's public key. A certificate from a certificate authority shows that it is his.",
                     "3. Ana encrypts the message with Ben's public key and sends it.",
                     "4. The thief sees scrambled data. The public key cannot unscramble it.",
                     "5. Ben decrypts it with his private key, which was never sent.",
                     "Check: had Ana used her own public key, only she could read the message.")),
    ],
    "csp_reading": [
        screen("Plan: find the sentence, then the label",
               "Every answer rests on a line you can point to. As you read, mark the purpose, the data that goes in, and "
               "each effect with the person it falls on. Then look at the word in the question: purpose, data, benefit, "
               "harm, cause or concern. Go to that mark first.",
               ["Purpose: what the makers set out to do. An effect that they did not plan is not the purpose.",
                "Most direct cause: the step just before the result. Causes further back are not the most direct.",
                "Privacy concern: say what is stored, who holds it, and who did not agree to it.",
                "Trap: a choice can be true in the world and still have no support in the passage."]),
        screen("Worked example: a wasted stop",
               "Sensors tell a city how full its trash bins are, and a program sends trucks only to full bins. Trips fell "
               "from 40 to 28 a week. But at the market, cardboard often covered the sensors, which then read “full” when "
               "the bins were not. What is the most direct cause of the wasted stops there?",
               ["Mark: purpose, data in, what the program does, effects.",
                "“Most direct” asks for the last step before the wasted stop."],
               steps("1. Purpose: send trucks only where they are needed.",
                     "2. Data in: how full each bin is. What the program does: chooses the stops.",
                     "3. Benefit: 40 − 28 = 12 fewer trips a week, or 30%.",
                     "4. Wasted stops: the program went where the reading said “full,” and the reading was wrong. So the "
                     "direct cause is faulty input data.",
                     "Check: the program followed its rule, so “an error in the program” has no support.")),
    ],
}
