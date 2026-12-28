"""Concept tables for AP Computer Science Principles; program-reading
questions come from csp_code."""
from __future__ import annotations

from .ap_core import table_of
from .concept_gen import topic
from . import csp_extra
from .csp_code import cp_assign, cp_binary, cp_cond, cp_list, cp_loop, cp_proc, cp_search
from .csp_extra import cp_bool, cp_each, two_of

TAGS = ["computer_science"]

OVERLAPS = {
    "csp_development": ("iterative development ~ incremental development; program documentation ~ comment; "
                        "run-time error ~ overflow error, logic error; program input ~ event, user interface; "
                        "pair programming ~ iterative development; program output ~ user interface; "
                        "testing ~ iterative development, incremental development; "
                        "program specification ~ program documentation; "
                        "debugging ~ testing, logic error, run-time error, syntax error, iterative development"),
    "csp_binary": ("bit ~ byte, binary number; analog data ~ sampling; digital data ~ sampling, pixel, character encoding; "
                   "abstraction ~ character encoding; lossy compression ~ pixel; byte ~ character encoding"),
    "csp_data": ("citizen science ~ crowdsourcing; data cleaning ~ data transformation, filtering; "
                 "information ~ visualization, correlation; data set ~ metadata; data bias ~ correlation"),
    "csp_programming": ("variable ~ assignment statement, initialization, data abstraction; "
                        "assignment statement ~ initialization; expression ~ arithmetic operator, order of operations, "
                        "modulus operator, Boolean value; string ~ concatenation, substring; "
                        "arithmetic operator ~ modulus operator, order of operations"),
    "csp_control": ("selection ~ conditional statement, nested conditional; conditional statement ~ nested conditional; "
                    "iteration ~ counted loop, condition-controlled loop, infinite loop; "
                    "condition-controlled loop ~ infinite loop; Boolean expression ~ relational operator, logical operator; "
                    "sequencing ~ hand tracing"),
    "csp_lists": ("list ~ element, index, traversal; element ~ index; append ~ insert; "
                  "procedure ~ procedural abstraction, library, return value; parameter ~ argument; "
                  "procedural abstraction ~ library; modularity ~ procedure, procedural abstraction; "
                  "application program interface (API) ~ library, procedural abstraction"),
    "csp_algorithms": ("efficiency ~ reasonable time, unreasonable time; heuristic ~ optimization problem; "
                       "decision problem ~ undecidable problem; algorithm ~ linear search, binary search; "
                       "simulation ~ random number generator; unreasonable time ~ optimization problem; "
                       "decidable problem ~ decision problem, algorithm"),
    "csp_internet": ("fault tolerance ~ redundancy, routing; protocol ~ TCP, IP address; packet ~ TCP, routing; "
                     "parallel computing ~ distributed computing; computer network ~ protocol, distributed computing; "
                     "Internet ~ computer network, routing, protocol; speedup ~ parallel computing; "
                     "computing system ~ computing device, computer network, Internet, distributed computing, parallel computing; "
                     "computing device ~ routing; path ~ routing, packet, computer network; "
                     "HTTP ~ protocol, World Wide Web"),
    "csp_impact": ("intellectual property ~ copyright, plagiarism; copyright ~ Creative Commons, plagiarism; "
                   "open source ~ open access, Creative Commons; digital footprint ~ targeted advertising; "
                   "computing bias ~ unintended consequence; computing innovation ~ unintended consequence"),
    "csp_safety": ("encryption ~ symmetric key encryption, public key encryption; "
                   "symmetric key encryption ~ public key encryption; public key encryption ~ certificate authority; "
                   "multifactor authentication ~ strong password; keylogging ~ malware; "
                   "personally identifiable information ~ cookie, phishing; phishing ~ rogue access point; "
                   "computer virus ~ malware; decryption ~ encryption, symmetric key encryption, public key encryption"),
}


def _t(skill, title, intro, block, extra=()):
    prefix = "cs_" + skill.split("_", 1)[1][:6]
    # every concept topic also asks two-answer questions, as the exam's last eight do
    return topic(skill, title, intro, block, prefix=prefix, tags=TAGS,
                 extra=[*extra, two_of(skill, prefix, OVERLAPS.get(skill, ""))], overlap=OVERLAPS.get(skill, ""))


TOPICS = [
    _t("csp_development", "Creative Development",
       "Programs are built by people, usually in teams, a piece at a time. This topic covers how a program is planned, "
       "written, tested and corrected, and the kinds of mistakes that turn up.", """
program input | data sent to a program for it to process | A user types a search term into an app. | A thermostat program receives a reading from its temperature sensor. | design
event | an action or occurrence, such as a click or key press, that a program responds to | A game starts when the player taps the screen. | Code runs each time the mouse moves over a button. | design
user interface | the part of a program through which a person gives it input and receives its output | Buttons, text boxes and menus let a customer place an order. | Designers rearrange an app's screens so that people can find the settings more easily. | design
iterative development | a process of repeatedly building, testing and refining a program | A team releases a rough version, gathers feedback and revises, cycle after cycle. | After each round of user testing, programmers go back and improve the design. | process
incremental development | a process of building a program in small pieces, making sure each works before adding the next | A student gets the login screen working, then adds the menu, then adds scoring. | A team finishes and tests one feature at a time, adding it to the working whole. | process
program documentation | a written description of what a program or part of a program does and how it was developed | A guide explains what each procedure in a project is for and how the pieces fit together. | A programmer records the purpose of an app and credits the authors of borrowed code. | process
comment | a note inside the code that explains it to people and is ignored when the program runs | A line beginning with a special symbol says "calculates the average" and has no effect on the output. | A programmer leaves explanations beside tricky lines for whoever maintains the code later. | process
pair programming | a practice in which two people write code together at one computer, one typing and one reviewing | Two students share a keyboard, trading roles every fifteen minutes. | One partner writes each line while the other watches for mistakes and suggests improvements. | process
syntax error | a mistake in which the rules of the programming language are broken, so that the program cannot run | A missing closing parenthesis stops a program before it starts. | The keyword DISPLAY is misspelled, and the program is rejected. | errors
logic error | a mistake that lets a program run but makes it behave incorrectly | A program averages three scores but divides by two, and prints the wrong result. | A game runs without complaint but awards points to the wrong player. | errors
run-time error | a mistake that occurs while a program is running and makes it stop unexpectedly | A program crashes when it tries to divide by zero. | An app halts when it asks for the tenth item of a list that has only five. | errors
overflow error | an error that occurs when a number is too large for the bits set aside to store it | A counter stored in 8 bits passes 255 and wraps around to 0. | Adding two large integers gives a negative result because the answer needs more bits than are available. | errors
program output | data that a program sends to a device, such as a screen or a speaker | A weather app shows tomorrow's forecast on a phone's screen. | A game plays a chime through the speaker when a level is finished. | design
program specification | a statement of the requirements that a program must meet | Before any code is written, a document lists what an attendance app must do: record each absence and email a weekly total. | A client and a programmer agree in writing on the inputs a tool will accept and the results it must give. | design
testing | the running of a program with chosen inputs to check that it gives the expected results | A programmer enters scores of 0, 100 and 101 to confirm that each one is handled as planned. | Before release, a team feeds an app the largest and smallest values it should accept and compares what it does with what it should do. | process
debugging | the finding and correcting of errors in a program | A programmer adds extra DISPLAY lines to see where a total first goes wrong, then repairs the faulty line. | After a crash is reported, a developer reproduces it, tracks it to one statement and corrects that statement. | process
"""),
    _t("csp_binary", "Binary & Data Representation",
       "Everything a computer stores, from numbers to songs, is a pattern of bits. The patterns mean something only "
       "because people agree on how to read them.", """
bit | the smallest unit of data, with a value of 0 or 1 | A single switch is either off or on. | One digit of a base-2 number is stored. | units
byte | a group of eight binary digits | Eight 0s and 1s together can represent 256 different values. | One character of plain English text is commonly stored in this much memory. | units
binary number | a number written in base 2, using only the digits 0 and 1 | The value thirteen is written 1101. | Each place in a numeral is worth twice the place to its right. | units
analog data | data whose values change smoothly and continuously | The air pressure of a sound wave rises and falls without steps. | The position of a clock's sweeping second hand passes through every point on the dial. | signals
digital data | data represented by separate, countable values | A song is stored as a long list of numbers. | A thermometer's readout shows 21.5, then 21.6, with nothing in between. | signals
sampling | the measurement of a continuous signal at regular intervals in order to store it as numbers | A recorder measures a sound wave 44,100 times each second. | A sensor reads the temperature once a minute to build a record of the day. | signals
abstraction | the reduction of complexity by hiding details and keeping only what matters for a purpose | A programmer works with a color's name without thinking about the bits that store it. | A subway map shows stations and lines but leaves out every street and building. | ideas
roundoff error | an error that occurs when a real number cannot be represented exactly with the bits available | A program computes 0.1 + 0.2 and gets 0.30000000000000004. | One third is stored as 0.3333333, so three of them do not quite add up to 1. | ideas
character encoding | a scheme that assigns a number to each letter, digit and symbol | In ASCII the capital letter A is stored as 65. | Unicode gives every symbol in the world's writing systems its own code. | ideas
pixel | the smallest element of a digital image, with a single color | A photo is a grid of tiny squares, each with its own red, green and blue values. | Zooming far into an image reveals individual colored squares. | ideas
lossless compression | a reduction in file size that allows the original data to be restored exactly | A zipped text file expands to precisely the document it came from. | Repeated runs of the same color are stored as a count and a color, and nothing is discarded. | compression
lossy compression | a reduction in file size that permanently discards some of the data | A photo saved at low quality is much smaller but cannot be returned to its original detail. | A music file drops sounds most listeners cannot hear in order to save space. | compression
""", extra=[cp_binary]),
    _t("csp_data", "Extracting Information from Data",
       "Data becomes useful when someone finds a pattern in it. Getting there means collecting, cleaning and "
       "combining data, and staying alert to what the data leaves out.", """
information | the meaning or patterns that people draw from data | Raw sales figures show, once charted, that ice cream sells best in July. | From thousands of readings a scientist concludes that a lake is warming. | ideas
metadata | data that describes other data | A photo file records the date, location and camera settings of the shot. | A song file stores its title, artist and length alongside the audio. | ideas
data set | a collection of related data, often organized in rows and columns | A file holds the name, height and team of every player in a league. | Researchers download ten years of weather readings for analysis. | ideas
data cleaning | the process of making data uniform and correcting or removing bad entries without changing its meaning | An analyst changes "NY", "N.Y." and "New York" to one spelling. | Rows with impossible ages, such as 250, are removed before analysis. | process
filtering | the selection of only the data that meets a condition | From a table of all students, a teacher shows only those with missing work. | A shopper limits search results to items under $20. | process
data transformation | the changing of every item of data in the same way to produce new values | A column of temperatures in Fahrenheit is converted to Celsius. | Each price in a table is multiplied by 1.08 to add sales tax. | process
visualization | the presentation of data in a chart, graph or map so that patterns are easier to see | A line graph shows that a city's bike rentals climb every summer. | A map shades each county by its vaccination rate. | process
correlation | a relationship in which two variables tend to change together | Towns with more libraries also tend to have higher test scores. | Ice cream sales and sunburns rise and fall together. | pitfalls
data bias | a systematic distortion in data caused by how it was collected or by whom it represents | A voice assistant trained mostly on men's voices understands women less well. | A survey taken only by phone leaves out people who have no phone. | pitfalls
scalability | the ability of a system to keep working well as the amount of data or the number of users grows | A site built for a hundred visitors still responds quickly with a million. | A company adds servers as its records grow from a thousand to a billion, and searches stay fast. | pitfalls
citizen science | research in which members of the public help collect or analyze data | Thousands of volunteers count birds in their backyards and submit the totals. | Home computer users classify photos of galaxies for astronomers. | sources
crowdsourcing | the practice of obtaining input, ideas or funding from a large number of people, usually online | A mapping app improves its traffic reports using updates sent by drivers. | An inventor raises money for a product from thousands of small online contributions. | sources
"""),
    _t("csp_programming", "Variables & Expressions",
       "A program stores values under names and computes new values from them. Read every assignment from right to "
       "left: work out the right side first, then store the result.", """
variable | a named place that holds a value, which can change while a program runs | A program keeps a player's points under the name score and updates them after each round. | The name total refers to 0 at first and to 15 after three additions. | storing
assignment statement | an instruction that stores a value under a name | The line count ← count + 1 replaces an old value with a new one. | A program evaluates the right side of an arrow and saves the result under the name on the left. | storing
initialization | the giving of a first value to a name before it is used | A program sets total ← 0 before a loop begins adding to it. | A game gives lives the value 3 when it starts. | storing
data abstraction | the practice of giving a collection of data a single name so that it can be used without attention to how it is stored | A program refers to an entire class roster by the name students. | A programmer changes how scores are stored without rewriting the code that uses the name scores. | storing
expression | a combination of values, names and operators that is evaluated to give a single value | The text (price * quantity) + tax works out to 53.5. | A program computes a + b * 2 and uses the result. | computing
arithmetic operator | a symbol that performs a calculation such as addition or multiplication | The symbols +, −, * and / appear in a formula. | A program uses * to find the area of a rectangle from its sides. | computing
modulus operator | an operation that gives the remainder when one whole number is divided by another | 17 MOD 5 evaluates to 2. | A program tests whether a number is even by checking that n MOD 2 equals 0. | computing
order of operations | the rules that decide which parts of a calculation are carried out first | 3 + 4 * 2 evaluates to 11, not 14. | Parentheses are added to make an addition happen before a multiplication. | computing
Boolean value | a value that is either true or false | The comparison 7 > 3 evaluates to true. | A flag named isRaining holds false. | computing
string | an ordered sequence of characters | The text "hello" is stored and displayed. | A program stores a user's name as letters in order. | text
concatenation | the joining of two pieces of text end to end | "sun" and "flower" are combined to make "sunflower". | A program builds a greeting by attaching a name to the word "Hello, ". | text
substring | a part of a longer sequence of characters | The first three letters of "calendar" are taken, giving "cal". | A program pulls the area code out of a phone number. | text
""", extra=[cp_assign]),
    _t("csp_control", "Selection & Iteration",
       "Every algorithm is built from three things: steps in order, choices, and repetition. Reading code means "
       "following which lines run, and how many times.", """
sequencing | the execution of statements one after another in the order they are written | A program asks for a name, then stores it, then displays a greeting, in that order. | Swapping two lines of a program changes its result. | structures
selection | the use of a condition to decide which part of a program runs | A program displays "pass" if a score is at least 60 and "retry" otherwise. | Code checks whether a password matches before opening an account. | structures
iteration | the repetition of part of a program | A block of code runs once for each of 30 students. | A program keeps asking for a password until the right one is entered. | structures
hand tracing | the following of a program on paper, one step at a time, to record how its values change | A student writes the value of each variable beside every line of a short program. | To find a bug, a programmer steps through the code on paper with sample input. | structures
conditional statement | a statement that runs a block of code only when a test is true | An IF block gives a discount when the total is over $50. | An IF with an ELSE prints one of two messages. | structures
nested conditional | an IF statement placed inside another IF statement | A program first checks whether a user is logged in and, only if so, checks whether the user is an administrator. | Inside the ELSE part of one IF, a second IF tests a further condition. | structures
Boolean expression | a piece of code that evaluates to true or false | The text (age ≥ 18) AND (hasTicket) works out to false. | A loop continues until x > 100 becomes true. | conditions
relational operator | a symbol that compares two values and gives true or false | The symbols =, ≠, <, >, ≤ and ≥ appear in conditions. | A program uses ≥ to test whether a score reaches the passing mark. | conditions
logical operator | a word, such as AND, OR or NOT, that combines or reverses true-or-false values | Two conditions are joined so that both must hold. | A condition is reversed by placing NOT in front of it. | conditions
counted loop | a block that repeats a fixed number of times | REPEAT 5 TIMES draws five squares. | A block runs exactly once for each of the 12 months. | loops
condition-controlled loop | a block that repeats until a test becomes true | REPEAT UNTIL(lives = 0) keeps a game running. | A program keeps halving a number until it is less than 1. | loops
infinite loop | a block whose ending condition is never met, so that it repeats forever | A program repeats until x = 0, but x only ever grows. | An app freezes because a condition that should end its repetition can never become true. | loops
""", extra=[cp_cond, cp_loop]),
    _t("csp_lists", "Lists & Procedures",
       "A list keeps many values under one name, and a procedure keeps many instructions under one name. Both let a "
       "programmer think about a whole instead of its parts.", """
list | an ordered collection of values under one name | A program stores a week's seven temperatures together as temps. | The values [3, 8, 5] are kept in order and referred to by a single name. | lists
element | an individual value in an ordered collection | In [3, 8, 5], the number 8 is one of three stored values. | A program changes the second value of a roster without touching the others. | lists
index | a number that gives the position of a value in an ordered collection | temps[3] refers to the third stored temperature. | A program uses the number 1 to reach the first name on a roster. | lists
traversal | the process of visiting each value of an ordered collection in turn | A FOR EACH loop adds every score to a running total. | A program checks the names on a roster one by one, from first to last. | lists
append | the adding of a value to the end of an ordered collection | After an operation, [3, 8, 5] becomes [3, 8, 5, 9]. | A new score is placed after all the existing scores. | lists
insert | the adding of a value at a chosen position in an ordered collection, shifting later values to the right | After an operation at position 2, [3, 8, 5] becomes [3, 9, 8, 5]. | A new name is placed third on a roster, and every later name moves down one place. | lists
procedure | a named group of instructions that can be run whenever it is called | A programmer writes drawSquare once and uses it in ten places. | A block of code named average takes scores and gives back their mean. | procedures
parameter | a name in a procedure's definition that receives a value when the procedure is called | In PROCEDURE area(width, height), the names width and height stand for whatever values are supplied later. | The definition of greet(name) uses name to stand for whatever the caller supplies. | procedures
argument | a value supplied to a procedure when it is called | In the call area(4, 7), the numbers 4 and 7 are passed in. | A program calls greet("Ada"), handing the text "Ada" to the procedure. | procedures
return value | the result a procedure sends back to the code that called it | The call max(3, 9) gives back 9, which is then displayed. | A procedure computes a total and hands it to the statement that asked for it. | procedures
procedural abstraction | the use of a procedure by its name and purpose, without needing to know how it works inside | A programmer calls sort(names) without ever reading the sorting code. | A procedure's body is rewritten to run faster, and the programs that call it need no changes. | procedures
library | a collection of procedures written by others that can be used in new programs | A programmer imports ready-made math functions instead of writing them. | An app uses an existing package to draw charts. | procedures
modularity | the division of a program into separate subprograms | A game's code is split into one procedure for drawing, one for scoring and one for reading input. | A team divides a large program into parts that can each be written and tested alone. | procedures
application program interface (API) | a specification of how the procedures in a library behave and how they are to be used | The published reference for a mapping package lists each procedure, the arguments it expects and what it gives back. | A programmer reads that getWeather(city) needs a city's name and returns a temperature, without ever seeing its code. | procedures
""", extra=[cp_list, cp_proc]),
    _t("csp_algorithms", "Algorithms & Efficiency",
       "An algorithm is a precise method for solving a problem. Some problems have fast algorithms, others have only "
       "slow ones, and for some no algorithm exists at all.", """
algorithm | a finite set of instructions that accomplishes a specific task | A numbered set of steps finds the largest of a group of numbers. | Step-by-step directions sort a deck of cards. | basics
simulation | a program that models a real-world process in order to study it | A model of traffic tests a new signal pattern without closing any streets. | A program imitates the spread of a disease under different vaccination rates. | basics
random number generator | a procedure that produces unpredictable values within a range | RANDOM(1, 6) is used to act as a die. | A game places each monster at an unpredictable spot on the map. | basics
linear search | a method that checks each item of a collection in order until the target is found | To find a name, a program looks at the first entry, then the second, and so on. | A method works on unsorted data but may have to examine every item. | search
binary search | a method that finds a target in sorted data by repeatedly halving the part still to be searched | A program checks the middle entry of a sorted roster, then discards the half that cannot contain the name. | A method finds one of a million sorted items in about twenty checks. | search
efficiency | a measure of how much time or memory a method needs as its input grows | One sorting method takes a second on data for which another takes an hour. | Programmers count how the number of steps rises as the input doubles in length. | cost
reasonable time | a running time that grows as a polynomial of the input size, such as n or n squared | Doubling the input makes a program take four times as long, which is still practical for large inputs. | A method needs n × n steps for n items. | cost
unreasonable time | a running time that grows exponentially or faster with the input size | Adding one more city doubles the time a route planner needs. | A method needs 2 to the power n steps, so 100 items are beyond any computer. | cost
heuristic | an approach that finds a good-enough solution when finding the best one would take too long | A delivery app picks a workable route by always driving to the nearest remaining stop. | A chess program evaluates only the most promising moves. | problems
optimization problem | a problem of finding the best solution among many possible ones | A planner looks for the shortest route that visits twenty cities. | A program searches for the cheapest way to pack orders into boxes. | problems
decision problem | a problem with a yes-or-no answer | Is 7,919 a prime number? | Does a path exist between two points in a maze? | problems
undecidable problem | a problem for which no single method can give a correct yes-or-no answer in every case | No program can tell, for every possible program and input, whether that program will eventually stop. | Computer scientists proved that a certain question can never be settled by one general procedure. | problems
decidable problem | a yes-or-no problem for which one method can be written that gives a correct answer for every input | "Is this whole number even?" can be answered correctly for every number by one short method. | For any word whatever, one procedure reports correctly whether or not it reads the same backward as forward. | problems
""", extra=[cp_search]),
    _t("csp_internet", "Networks & the Internet",
       "The Internet is a network of networks. It works because every device follows the same rules, and it keeps "
       "working because data has more than one way to get anywhere.", """
computer network | a group of connected computing devices that can send and receive data | The laptops, printers and phones in an office are linked so that they can share files. | Two computers joined by a cable exchange messages. | structure
packet | a small chunk of data, with addressing information, sent from one device to another | A photo is broken into many numbered pieces that travel separately and are reassembled. | Each piece of a message carries the address of its destination. | structure
routing | the process of finding a path for data from sender to receiver | Devices along the way pass a message from one to the next toward its destination. | Data crossing a continent passes through a dozen machines, each choosing the next hop. | structure
protocol | an agreed set of rules for how devices communicate | Every device on the Internet formats and addresses data in the same agreed way. | Two machines made by different companies exchange data because they follow a shared standard. | rules
IP address | a unique number assigned to a device on the Internet | A laptop is identified on the Internet as 203.0.113.25. | Data reaches the right machine because each one has its own numeric label. | rules
TCP | a set of rules that makes sure pieces of data arrive complete and in order, resending any that are lost | A file transfer waits for a missing piece to be sent again before finishing. | Pieces of a web page that arrive out of order are put back in sequence. | rules
World Wide Web | a system of linked pages and files that is reached over the Internet | A student clicks a link and moves from one page to another on a different server. | Browsers request documents from servers using HTTP. | rules
bandwidth | the maximum amount of data that can be sent over a connection in a given time | A home connection is rated at 300 megabits per second. | A video stutters because the link cannot carry enough data each second. | performance
fault tolerance | the ability of a system to keep working when some of its parts fail | A service keeps delivering messages after one of its cables is cut. | A website stays online when one of its servers crashes. | performance
redundancy | the inclusion of extra components or paths that can take over if others fail | Two cities are joined by several separate cables instead of one. | A data center keeps duplicate servers ready. | performance
parallel computing | the splitting of a task into parts that run at the same time on several processors | A four-core chip renders four sections of an image at once. | A program finishes sooner because separate processors handle separate pieces simultaneously. | computing
distributed computing | the use of many separate computers, connected to one another, to work on one problem | Thousands of home computers each analyze a slice of telescope data. | A search company spreads a query across machines in several data centers. | computing
Internet | a worldwide network of interconnected networks that all use the same open protocols | A home network, a university network and a phone company's network are joined, so a device on any one can reach a device on the others. | A message leaves a school's network, crosses several networks owned by different companies and arrives on another continent. | structure
sequential computing | a model in which operations are carried out in order, one at a time | A single processor adds up a million numbers, taking them strictly one after another. | A program's three steps take 4, 6 and 5 seconds, and the whole run takes 15 seconds because no two steps overlap. | computing
speedup | the time a task takes when run sequentially divided by the time it takes when run in parallel | A job that needs 60 seconds on one processor needs 20 seconds on four, a ratio of 3. | A team divides a calculation's old running time of 50 seconds by its new time across eight cores, 20 seconds, and reports 2.5. | performance
computing device | a physical object that can run a program | A router in a hall closet runs the software that forwards a household's data. | A sensor strapped to a water pipe runs a small program that reports each leak it detects. | structure
computing system | a group of computing devices and programs that work together for a common purpose | A doorbell camera, a phone and the app that links them work together to show a visitor's face. | A store's cash registers, its inventory server and their software act as one to keep the stock count current. | structure
path | a sequence of directly connected devices that begins at the sender and ends at the receiver | A message goes from a laptop to a router, to a second router and then to a server, each joined to the next. | A diagram traces the five linked machines that a request crosses between a phone and a website. | structure
HTTP | the protocol that browsers and servers use to request and deliver the pages of the World Wide Web | A browser asks a server for a page, and the server sends it back, both following the Web's own agreed rules. | The first letters of a page's address name the set of rules by which the page will be fetched. | rules
"""),
    _t("csp_impact", "Impact of Computing",
       "A computing innovation changes how people live, and not always as its makers intended. This topic covers who "
       "benefits, who is left out, and who owns what is made.", """
computing innovation | a new product or process that includes a program as a necessary part of how it works | A self-driving car depends on software to interpret its sensors. | A fitness tracker counts steps and syncs them to a phone app. | society
unintended consequence | an effect of a new technology that its creators did not plan or foresee | A photo-sharing app built for fun becomes a tool for spreading false rumors. | A navigation app sends heavy traffic through quiet residential streets. | society
digital divide | the gap between those who have access to computing and the Internet and those who do not | Students in a rural district cannot do online homework because few homes have broadband. | Older residents of a town miss services that have moved to smartphone apps. | society
computing bias | unfairness in a system that reflects the prejudices or limits of its data or designers | A hiring program trained on past decisions favors applicants who resemble earlier hires. | A face-recognition system makes more mistakes for people who were scarce in its training photos. | society
targeted advertising | the showing of ads chosen according to data collected about a person | After searching for hiking boots, a user sees boot ads on unrelated sites. | A store's app promotes baby products to a customer whose purchases suggest a pregnancy. | society
digital footprint | the trail of data a person leaves behind through online activity | Years of posts, searches and purchases can be assembled into a detailed profile. | An employer finds an applicant's old comments on a public forum. | society
intellectual property | creations of the mind, such as writing, music and software, that the law protects | A songwriter's lyrics cannot legally be sold by someone else without permission. | A company's source code belongs to it and may not be copied freely. | ownership
copyright | the legal right of a creator to control the copying and use of an original work | A photographer can stop a website from using her picture without permission. | A novel may not be reprinted without its author's consent. | ownership
Creative Commons | a set of public licenses that let creators state in advance how others may use their work | A musician marks a song as free to share as long as she is credited. | A photographer chooses a license that allows reuse but not commercial sale. | ownership
open source | software whose code is made freely available for anyone to use, study and change | Volunteers around the world improve a web browser whose code is published online. | A company builds a product on a free operating system and adapts its code. | ownership
open access | research made freely available online, with no cost to read it and few limits on its use | A journal lets anyone read its articles without a subscription. | A university posts its researchers' published studies online for anyone to download at no charge. | ownership
plagiarism | the presentation of someone else's work as one's own | A student submits code copied from a website without credit. | An essay reuses a classmate's paragraphs with no acknowledgment. | ownership
"""),
    _t("csp_safety", "Safe Computing",
       "Personal data is valuable to its owner and to thieves. Know the common attacks by how they work, and the "
       "defenses by what they protect.", """
personally identifiable information | data that can be used to identify a specific person | A form asks for a full name, home address and Social Security number. | A leaked file links each customer's birth date to a phone number. | privacy
cookie | a small file that a website stores in a browser to remember information about the user | A shopping site keeps items in a cart between visits. | A site recognizes a returning visitor without asking for a login again. | privacy
encryption | the scrambling of data so that only someone with the right key can read it | A message is turned into unreadable text before being sent. | A stolen laptop's files cannot be opened without the owner's key. | protection
symmetric key encryption | a method in which the same secret key is used both to scramble and to unscramble a message | Two friends agree on one password and use it both to lock and to unlock their notes. | Sender and receiver must find a safe way to share a single secret beforehand. | protection
public key encryption | a method in which a message is scrambled with a key anyone may know and unscrambled with a private key only the receiver holds | A browser locks a credit card number with a store's published key, and only the store can unlock it. | Anyone can send Ana a secret message, but only Ana's private key can open it. | protection
certificate authority | an organization that issues digital certificates confirming who owns an encryption key | Before showing a padlock icon, a browser checks that a trusted third party vouches for a site's identity. | A company applies to a recognized issuer for proof that its website is genuine. | protection
multifactor authentication | the requirement of two or more kinds of proof of identity to gain access | A bank asks for a password and then a code sent to the user's phone. | An office door needs both a badge and a fingerprint. | protection
strong password | a login secret that is easy for its owner to remember but hard for anyone else to guess | A user replaces "soccer" with a long phrase of unrelated words that she can recall and no one who knows her could guess. | A site rejects any login secret that is short or found in a dictionary. | protection
phishing | an attempt to trick someone into revealing private information by posing as a trusted source | An email that appears to come from a bank asks the reader to "confirm" a password on a fake site. | A text message claiming to be from a delivery service links to a counterfeit login page. | attacks
keylogging | the recording of every key a person presses in order to steal passwords and other information | Hidden software on a library computer captures everything typed, including logins. | A small device plugged in behind a keyboard stores each keystroke. | attacks
malware | software designed to damage a system or take control of part of it | A downloaded "free game" secretly locks the owner's files and demands payment. | A program installed without consent uses a computer to send spam. | attacks
rogue access point | a wireless connection point that gives unauthorized access to a secure network or intercepts its traffic | An attacker sets up Wi-Fi named "Airport Free" and reads what travelers send through it. | An employee plugs an unapproved wireless router into the office network, opening it to outsiders. | attacks
computer virus | a malicious program that can copy itself and get into a computer without permission | An infected email attachment, once opened, attaches copies of itself to other files on the computer. | A harmful program hides inside a legitimate one and spreads to each new machine that runs it. | attacks
decryption | the turning of scrambled data back into readable form | A bank's server uses its private key to recover the card number that a browser sent in scrambled form. | A friend types the shared secret, and a jumbled note becomes readable again. | protection
"""),
]

# Topics that are all programs: every question shows a listing to trace.
_PROGRAMS = {
    "csp_tracing": [cp_assign, cp_cond, cp_loop, cp_bool],
    "csp_procedures": [cp_list, cp_proc, cp_each],
    **csp_extra.CODE_FAMILIES,
}

FAMILIES = {
    **table_of(*TOPICS),
    **{skill: {d: list(fns) for d in ("easy", "medium", "hard")} for skill, fns in _PROGRAMS.items()},
    "csp_reading": csp_extra.reading_families(),
}

UNITS = [
    ("csp_u1", "Big Idea 1 · Creative Development", ["csp_development"]),
    ("csp_u2", "Big Idea 2 · Data", ["csp_binary", "csp_data"]),
    ("csp_u3", "Big Idea 3 · Algorithms & Programming",
     ["csp_programming", "csp_tracing", "csp_control", "csp_lists", "csp_procedures", "csp_algorithms", "csp_robot"]),
    ("csp_u4", "Big Idea 4 · Computer Systems & Networks", ["csp_internet"]),
    ("csp_u5", "Big Idea 5 · Impact of Computing", ["csp_impact", "csp_safety", "csp_reading"]),
]

TITLES = dict(csp_extra.TITLES)
CARDS = dict(csp_extra.CARDS)
# the reading sets are written by hand: ten questions a lesson, and no bank beyond them
TIERS = {"csp_reading": tuple((d, len(fns)) for d, fns in FAMILIES["csp_reading"].items())}
BANK = {skill: 12 for skill in FAMILIES if skill != "csp_reading"}
