"""Exam-length student drafts for AP English Language, with their questions.

Nine drafts of 250 to 350 words in four or five paragraphs, three in each tier, written
for this app with faults that a careful student could leave: a thesis that says little,
evidence that covers less than the claim, a point in the wrong place, a tone that slips.
The facts in them were looked up (docs/fact-checks/v320-lang.md); the people, the schools
and the town of Easton Falls are invented.

Each draft has eight questions, two for each writing category of the course:

    aud  openings, endings and audience    evi  claims and evidence
    org  organization and transitions      rev  revising for style and clarity

SHORT_AUD adds four questions of the first kind to each of the six short drafts of
lang_writing.py, so the new topic has lessons of its own.

A question is (skill, prompt, right answer, [(wrong answer, note) x3], explanation).
"""
from __future__ import annotations

DRAFTS2 = []       # {"id", "tier", "title", "text", "questions"}


def _d(sid, tier, title, body, questions):
    assert len(questions) == 8, title
    for skill in ("aud", "evi", "org", "rev"):
        assert sum(q[0] == skill for q in questions) == 2, (title, skill)
    DRAFTS2.append({"id": sid, "tier": tier, "title": title, "text": body.strip(), "questions": questions})


_d("penny", "easy", "Goodbye to the Penny", """
(1) On November 12, 2025, the United States Mint in Philadelphia struck its last penny meant for circulation, ending a run of 232 years. (2) Many people were sad about it. (3) I have a jar of pennies on my dresser, and I did not mind at all. (4) The penny is something that people have opinions about.

(5) The first problem with the penny was its cost. (6) In 2024 it cost the Mint 3.69 cents to make a coin worth one cent, and the government lost about 85 million dollars on pennies that year. (7) People drop them on the sidewalk and do not bend down for them. (8) A business that sold each thing it made for less than a third of what it cost to make would not stay open for long.

(9) The second problem was time. (10) Every person who counts out four pennies at a register holds up a line of people behind them. (11) A few seconds may not sound like much. (12) They add up over a day, and a cashier spends the end of every shift counting what is left in the drawer.

(13) Some people worry that stores will now round every price up and cheat them. (14) When a cash total is rounded to the nearest nickel, some totals go up and some go down. (15) A total of $4.02 becomes $4.00, and a total of $4.03 becomes $4.05. (16) Anyone who pays with a card still pays the exact amount. (17) And nobody has to throw away the pennies that already exist, because they are still legal money and a store may still take them.

(18) The penny had a good run, and it will be in drawers and fountains for a long time. (19) For these reasons, the penny is something that we can live without.
""", [
    ("aud", "The writer wants to revise sentence 2 to show understanding of readers who miss the penny. Which version does so most effectively?",
     "To anyone who grew up picking up lucky pennies, it was a real loss, if a small one.",
     [("Some people were sad about it, but people get used to every change in the end.", "It names the feeling and in the same breath tells these readers to get over it."),
      ("The event was widely reported, and a number of people reacted to it strongly.", "It says that there was a reaction but shows no understanding of what people felt."),
      ("People who collect coins predicted that the last ones would be valuable.", "Collectors hoping for a profit are not people who miss the penny.")],
     "The lucky penny gives the feeling a cause that the reader can recognize, and “a real loss, if a small one” respects it without giving up the argument."),
    ("evi", "Which choice would best replace sentence 4 as a thesis for the whole draft?",
     "The penny cost too much to make and too much time to use, and we will do well without it.",
     [("The penny, which had been made since the 1790s, deserved a better farewell than the one it got.", "The draft never argues about how the penny was sent off."),
      ("The penny raises questions about cost, time and fairness that every American ought to consider.", "It names the subjects but takes no side."),
      ("The penny was only the first coin that the government should stop making for these reasons.", "The draft says nothing about any other coin.")],
     "It takes a position and names the two reasons that paragraphs 2 and 3 develop."),
    ("org", "The writer is considering deleting sentence 7. Should the sentence be deleted?",
     "Yes, because it breaks into the discussion of the coin’s cost.",
     [("Yes, because it contradicts the claim that pennies waste people’s time.", "People who leave pennies on the ground do not contradict anything about the register."),
      ("No, because it proves that the government lost money on the penny.", "The loss is shown by the figures in sentence 6, not by pennies on the sidewalk."),
      ("No, because it introduces the subject of the paragraph that follows.", "The next paragraph is about time at the register.")],
     "Sentence 6 gives the cost and sentence 8 compares it with a business. The dropped pennies belong to a different point."),
    ("rev", "Which revision of sentence 10 is the clearest?",
     "Every person who counts out four pennies at a register holds up everyone else in line.",
     [("Every person who counts out four pennies at a register holds up a line of people that are behind them there.", "This only adds words; “them” is as unclear as before."),
      ("People who count out four pennies at a register hold up a line of people behind it.", "Now the line seems to stand behind the register."),
      ("Counting out four pennies at a register, a line of people is held up behind each person.", "The opening phrase seems to say that the line is counting the pennies.")],
     "In the draft, “them” could mean the person or the pennies. “Everyone else in line” removes the doubt and is shorter."),
    ("rev", "Which is the best way to combine sentence 11 with the beginning of sentence 12?",
     "A few seconds may not sound like much, but they add up",
     [("A few seconds may not sound like much, they add up", "This is a comma splice: “they add up” is a sentence of its own."),
      ("A few seconds may not sound like much, so they add up", "“So” makes the first statement the cause of the second, which it is not."),
      ("A few seconds, which may not sound like much, and they add up", "The words before “and” never become a complete sentence.")],
     "The two ideas pull against each other, and “but” says so."),
    ("org", "Which transition would best begin sentence 14 to show its relation to sentence 13?",
     "In fact,",
     [("For example,", "Sentence 14 corrects the worry; it is not an example of it."),
      ("Similarly,", "What follows is unlike what people fear."),
      ("As a result,", "The way rounding works is not caused by the worry.")],
     "Sentence 13 reports a mistaken fear, and sentence 14 says how rounding really works."),
    ("evi", "Which addition after sentence 16 would give the strongest support to the claim that rounding does little harm to shoppers?",
     "A study of grocery prices in Canada, which gave up its penny years ago, found that rounding gains a typical store only about $157 a year.",
     [("A store owner on our street says that rounding is fair and that none of his customers have complained about it so far.", "One owner who gains from rounding is weak evidence, and customers may not have noticed."),
      ("Rounding is used in several other countries, and shoppers there have gone on buying food and clothing just as before.", "That people still shop does not show what rounding costs them."),
      ("In theory a total is as likely to go down as up, so over a year of shopping the differences ought to cancel out.", "The reasoning is fair, but it is a prediction, and a measured result is stronger.")],
     "It gives a measured amount from a place where the change has already happened, and the amount is tiny for a whole store in a year."),
    ("aud", "Which revision of sentence 19 would make the most effective ending?",
     "The jar on my dresser can stay where it is, but nobody needs to make another penny to put in it.",
     [("In conclusion, the penny cost too much, it wasted people’s time, and rounding is not a problem.", "It repeats the paragraphs in order and leaves the reader with nothing new to hold."),
      ("The nickel, which also costs more to make than it is worth, should be the next coin to go.", "A new claim in the last line starts an argument that the draft does not make."),
      ("The government made the right choice for its budget, and it should have made it years before now.", "It ends on the budget alone and adds a complaint about timing that the draft has not argued.")],
     "It returns to the jar in sentence 3 and states the writer’s position through it."),
])

_d("umpire", "easy", "Leave the Umpire In", """
(1) Baseball has a new rule that fans are still arguing about. (2) In 2026 the major leagues began using the ABS Challenge System, which lets players question a call of ball or strike. (3) Twelve cameras track every pitch, and a picture on the scoreboard shows whether the umpire was right. (4) I catch for my school team, so I think about this a lot, and I think it is the right amount of technology for the game.

(5) Some people think that the system gets rid of the umpire, but it doesn’t. (6) A person still calls every pitch, and each team only starts the game with two challenges. (7) If a team is right it gets to keep the challenge, and if it is wrong the challenge is gone. (8) Only the pitcher, the catcher or the batter may ask. (9) Nobody can shout for a review from the dugout.

(10) The challenges are also really quick. (11) In 288 spring training games in 2025, the league counted about four challenges a game, and each one took about 14 seconds. (12) I went to a game once where a replay review took so long that my friend left to get a pretzel and was back before it was over. (13) Baseball already has a lot of waiting around in it, so it does not need more. (14) Fans like the new system.

(15) My coach, who used to umpire, does not like it. (16) He says that part of the job is living with your mistakes. (17) I respect that, but umpires do make mistakes, and the players can tell. (18) In those same spring games, just over half of the challenges, 52 percent, ended with the call being changed.

(19) Some fans want to go further and have the machine call every pitch. (20) I would hate that. (21) I spend hours learning how to hold a borderline pitch still, and there would be no reason to learn it anymore, and the umpire would just stand there and repeat whatever his earpiece says.
""", [
    ("aud", "Which sentence, added before sentence 1, would best draw in readers who do not follow baseball?",
     "Suppose that twice in every test you could ask a computer to check your teacher’s red pen.",
     [("Baseball is often called the national pastime, and people have been playing it for a very long time.", "This is general praise that gives an outsider no way into the subject."),
      ("The ABS Challenge System went through several seasons of trials in the minor leagues before this one.", "The detail means something only to people who already know the game."),
      ("A strike is a pitch that crosses home plate over a certain height and below another one.", "It gives newcomers a rule to learn before they have any reason to care about it.")],
     "It turns the rule into something that any student can imagine wanting, with the same limit of two."),
    ("rev", "Which is the most effective way to combine sentences 8 and 9?",
     "Only the pitcher, the catcher or the batter may ask; nobody can shout for a review from the dugout.",
     [("Only the pitcher, the catcher or the batter may ask, nobody can shout for a review from the dugout.", "The comma is asked to join two full statements about who may speak, and it is too weak for that."),
      ("Although only the pitcher, the catcher or the batter may ask, nobody can shout for a review from the dugout.", "“Although” promises a contrast, but the two statements agree."),
      ("Only the pitcher, the catcher or the batter may ask, because nobody can shout for a review from the dugout.", "This turns a result of the rule into its cause.")],
     "The second statement says the first from the other side, and a semicolon is enough to join them."),
    ("org", "The writer is considering deleting sentence 12. Should it be kept or deleted?",
     "Kept, because it helps readers feel how short the challenges are",
     [("Kept, because it proves that replay reviews in general take too long", "One pretzel is a comparison, not proof about all reviews."),
      ("Deleted, because a personal story has no place in an argument", "A brief, relevant story is a fair kind of evidence, and this one sets up a contrast."),
      ("Deleted, because it repeats the figures that are given in sentence 11", "It gives no figures; it describes a different kind of review.")],
     "Set beside a wait long enough to buy a pretzel, 14 seconds sounds as short as it is."),
    ("evi", "Which revision of sentence 14 supports its claim best?",
     "In a league survey that spring, 72 percent of fans said that the system had improved their experience.",
     [("Fans like the new system, and several who sat near us said that they had never seen anything like it.", "A few neighbors cannot stand for fans in general, and novelty is not approval."),
      ("Fans like the new system, which was tried in the minor leagues before it came to the major leagues.", "How the system was tested does not show what fans think of it."),
      ("Fans like the new system, since about four challenges a game is enough to be exciting but not enough to be boring.", "It explains why fans might like it, and gives no evidence that they do.")],
     "It replaces a bare claim with the answers of the people it is about."),
    ("org", "Which sentence, added at the beginning of paragraph 4 (before sentence 15), would best introduce the paragraph?",
     "Not everyone who knows the game agrees with me.",
     [("There is one more advantage to the new system.", "The paragraph brings in an objection, not another advantage."),
      ("Umpires have reasons of their own for liking it.", "The paragraph turns to a former umpire who does not like it."),
      ("The league collected other figures that spring.", "The figures come later and serve as an answer; the coach comes first.")],
     "It moves from the points in favor of the system to someone whose opinion counts and who dislikes it."),
    ("evi", "Which sentence, added after sentence 18, would best keep readers from concluding that umpires miss half of all pitches?",
     "Those were only the pitches that players chose to question, a small share of the total.",
     [("The rest of the challenges, 48 percent, ended with the umpire’s call left as it was.", "This is true, but a reader could still think that half of all calls are wrong."),
      ("Umpires train for many years before they are allowed to work in the major leagues.", "Their training does not explain what the 52 percent refers to."),
      ("Catchers were right more often than pitchers were when they asked for a review.", "Who asks best is another subject, and the misunderstanding remains.")],
     "The 52 percent is a share of the challenges, and only about four pitches a game were challenged."),
    ("rev", "Which phrase should replace “does not like” in sentence 15 to give the most exact account of the coach’s view?",
     "objects to",
     [("cannot follow", "He understands the system; he disagrees with it."),
      ("has heard about", "This says that he knows of the system, not what he thinks of it."),
      ("is furious at", "His reason is a calm one, about what the job asks of an umpire.")],
     "He has a reason, given in sentence 16, and “objects to” is the word for disagreement with a reason."),
    ("aud", "The draft stops after a point about catchers and umpires. Which final sentence would best bring the reader back to the writer’s main position?",
     "A few challenges a game will catch the worst calls and leave the rest to people.",
     [("The system is not perfect, and the league may well change it again in a few years.", "It leaves the reader with a doubt that the draft has never raised."),
      ("The league should look next at how much time pitchers take between innings.", "It opens a new subject in the last line."),
      ("Catchers will get better at knowing when to challenge and when to keep quiet.", "This is a fair guess about one position, not a judgment on how much technology is right.")],
     "It restates sentence 4, “the right amount of technology,” in the terms that the draft has explained since then."),
])

_d("gym", "easy", "Open the Gym at Six-Thirty", """
(1) At 6:30 on most mornings there are already students outside Hollis High School. (2) The doors open at 7:15. (3) Some of them come early because their parents start work early, and some because the only bus from the north side gets here at 6:25, which is not their fault. (4) In the winter they stand in the dark. (5) The school should do something about this.

(6) The gym is the right room to open. (7) It has its own entrance, so the rest of the building could stay locked. (8) It has lights, heat and restrooms. (9) It was painted two summers ago in the school colors. (10) Students could shoot around, or walk laps, or just sit in the bleachers and finish the homework that they didn’t finish the night before.

(11) The main cost would be someone to watch the room. (12) I asked Mr. Dolan, the athletic director, and he told me that an aide costs the school $19 an hour. (13) For forty-five minutes a day over a school year of 180 days, that comes to $2,565. (14) That is a lot of money to some people. (15) The student council raised $3,100 at last year’s auction and has not decided how to spend it.

(16) A few teachers worry that students will come to first period all tired and sweaty. (17) So last Thursday I went outside with a notebook and asked the twelve students who were there what they would do in an open gym. (18) Nine of them said that they would sit down, because it was 6:40 in the morning. (19) Exercise is good for people, and a lot of studies have shown it.

(20) I am asking the principal to try this for one month, starting in January. (21) If nobody comes, then the school has not lost very much. (22) If thirty students come, we will find out how many people we have been leaving in the parking lot.
""", [
    ("rev", "Which is the most effective way to combine sentences 1 and 2?",
     "At 6:30 on most mornings, forty-five minutes before the doors open, there are already students outside Hollis High School.",
     [("At 6:30 on most mornings there are already students outside Hollis High School, the doors open at 7:15.", "A comma cannot hold these two sentences together; one of them has to lean on the other."),
      ("Opening at 7:15, there are already students outside the doors of Hollis High School at 6:30 on most mornings.", "The sentence seems to say that the students open at 7:15."),
      ("There are already students outside Hollis High School at 6:30 on most mornings, so the doors open at 7:15.", "“So” makes the students’ arrival the reason for the opening time, which it is not.")],
     "It joins the two times and does the subtraction for the reader, so the length of the wait stands out."),
    ("rev", "The writer wants sentence 4 to help readers picture the scene. Which version does this best without overstating?",
     "In January they stand in the dark with their hoods up and their hands in their sleeves.",
     [("In the winter they stand in the dark, and this is a very unpleasant thing to have to do.", "It tells the reader what to feel and gives nothing to see."),
      ("In the winter they are made to suffer conditions that no human being should endure.", "The claim is too strong for a cold parking lot and may cost the writer the reader’s trust."),
      ("In the winter they stand in the dark for forty-five minutes until somebody lets them in.", "It tells how long they wait, which is useful, but it gives the reader nothing to see.")],
     "Hoods and sleeves are things that a reader can see, and they show the cold without a complaint."),
    ("evi", "Which choice would best replace sentence 5 as the thesis of the draft?",
     "The school should open its gym at 6:30 so that these students have a warm, supervised place to wait.",
     [("The school should understand how hard it is for these students to stand outside in every kind of weather.", "Understanding is not a proposal, and the draft goes on to make one."),
      ("The school should change its bus schedule and its hours to suit the families who live on the north side.", "The draft never asks for a new schedule."),
      ("The school should ask its students what they need in the morning and then find some way to provide it.", "The writer already knows what to ask for and argues for it in the next paragraph.")],
     "It says what the school should do, when, and why, and each part is taken up later."),
    ("org", "Which sentence in paragraph 2 does the least to show that the gym is “the right room to open”?",
     "Sentence 9",
     [("Sentence 7", "The separate entrance is a reason: the rest of the building could stay locked."),
      ("Sentence 8", "Light, heat and restrooms are just what the waiting students need."),
      ("Sentence 10", "It shows that the room would suit students who want different things.")],
     "The new paint may please people, but it does not make the gym a better place to wait."),
    ("aud", "The draft will be sent to the principal. Which revision of sentence 14 would be most useful to that reader?",
     "That is less than $15 for each day that the gym would be open.",
     [("That is a small price for anyone who truly cares about students.", "It suggests that a principal who hesitates does not care, which is no help and may offend."),
      ("That is less than some teams here spend on new uniforms in a year.", "It sets the gym against the teams, and gives the principal no figure to check."),
      ("That is a figure that I worked out with a great deal of care.", "The principal can check the arithmetic; what helps is a way to judge the amount.")],
     "$2,565 over 180 days is $14.25 a day, a figure that a person planning a budget can weigh."),
    ("org", "Which transition would best begin sentence 15?",
     "Fortunately,",
     [("Similarly,", "The council’s money is not like the cost; it is a way to meet it."),
      ("As a result,", "The auction was held last year and was not caused by this cost."),
      ("For instance,", "The money is not an example of anything in sentence 14.")],
     "The sentence before is about the cost, and this one offers money that could pay for it."),
    ("evi", "Which sentence should replace sentence 19 in order to finish the answer to the teachers’ worry?",
     "The other three said that they would shoot baskets for a while and then change their shirts.",
     [("The other three are on teams that practice after school, so they know how to handle this.", "It says who the three are but not what they would do at 6:30, which is what the teachers asked."),
      ("Students who move around in the morning pay closer attention in class, according to many experts.", "The experts are not named, and the worry about sweat is not met."),
      ("Students at other schools are allowed to use the gym before class without causing any trouble.", "No school is named, so a teacher has no reason to accept it.")],
     "Nine would sit and three would play and change, which accounts for all twelve students and speaks to the worry itself."),
    ("aud", "A classmate says that the draft should end by demanding that the gym be opened for good. What is the best reason to keep the last paragraph as it is?",
     "A short trial is easier for a principal to agree to.",
     [("A final paragraph should never make a strong demand.", "Some do so effectively; what matters is this reader and this request."),
      ("A trial would let the writer avoid the question of cost.", "The cost has been discussed openly, in paragraph 3."),
      ("A list of the reasons already given makes a clear ending.", "The paragraph does not repeat the reasons; it asks for something.")],
     "A month costs little and can be stopped, so the reader risks almost nothing by saying yes."),
])

_d("captions", "medium", "With the Captions On", """
(1) My father thinks that people my age have ruined their hearing. (2) His proof is that we watch everything with the captions on, even when it is in English. (3) He is right that we do. (4) In a YouGov poll of a thousand adults, taken in the summer of 2023, 63 percent of those under thirty said that they would rather watch with subtitles. (5) Among all adults the figure was 38 percent. (6) The reasons have little to do with bad ears.

(7) One reason is where we watch. (8) In a 2025 poll by the Associated Press and NORC, about a third of the people who use captions said that they turn them on because they are somewhere noisy. (9) My father has always watched in a living room with the door shut. (10) My sister watches on the bus, and I mostly watch in bed with the sound down, because we share a room and one of us is usually asleep.

(11) The sound itself has changed as well. (12) In older movies the actors spoke up, toward a microphone that hung over the set. (13) Now they are allowed to mumble. (14) In the same AP-NORC poll, about a quarter of the people who use captions said that the audio is poor. (15) A friend of mine who wants to be a sound editor says that movies are mixed for theaters with huge speakers, so the quiet parts disappear when you play them on a laptop.

(16) What my father really does not like is that reading pulls your eyes away from the actors. (17) That is a fair point, and I have definitely missed things that way. (18) But captions have also taught me things. (19) I know how to spell the name of every character, and I catch jokes that he misses. (20) He turned them on himself last month for a show set in Scotland.

(21) Captions are not going away.
""", [
    ("aud", "How does paragraph 1 treat readers who share the father’s opinion?",
     "It gives the opinion a likable voice and grants part of it.",
     [("It uses figures to show that few people share their opinion.", "The figures show that young people do use captions, which is the part the father has right."),
      ("It promises them that the writer will come to agree with it.", "The writer has already said that the reasons “have little to do with bad ears.”"),
      ("It tells them that poor hearing is not a serious problem.", "The writer denies that hearing is the cause, not that it matters.")],
     "The father is teased, not scolded, and “He is right that we do” concedes the fact before the cause is disputed."),
    ("rev", "Which is the best way to join sentence 5 to the end of sentence 4 (“... they would rather watch with subtitles”)?",
     "subtitles, compared with 38 percent of all adults.",
     [("subtitles, among all adults the figure was 38 percent.", "“Among all adults the figure was 38 percent” is a complete sentence, and a comma cannot attach it."),
      ("subtitles, because among all adults the figure was 38 percent.", "One percentage is not the cause of the other."),
      ("subtitles, which was 38 percent among all adults.", "“Which” has nothing to refer to; subtitles were not 38 percent.")],
     "“Compared with” sets the two shares side by side in the fewest words."),
    ("evi", "The writer wants to revise sentence 6 so that it prepares readers for the line of reasoning in the draft. Which version does this best?",
     "The reasons have less to do with our ears than with where we watch and how movies are now made.",
     [("The reasons are many, and each of them says something about the kind of world that we now live in.", "It promises something large and vague that the draft does not deliver."),
      ("The reasons that my father gives are wrong, and this essay will explain why he ought to change his mind.", "It announces an argument with the father but none of the reasons to come."),
      ("The reasons have to do with our ears, which are busier than the ears of any generation that came before us.", "This contradicts the draft, which says that ears are not the cause.")],
     "“Where we watch” is the subject of paragraph 2 and “how movies are now made” that of paragraph 3."),
    ("evi", "A reader points out that sentence 8 describes people of every age who use captions, although the draft is about the young. Which addition after it would answer best?",
     "Among those under forty-five the share was 40 percent; among older people it was 25 percent.",
     [("The poll was taken in August of 2025, and it questioned more than a thousand adults.", "The date and the size make the poll look sound, but they say nothing about age."),
      ("Older people, by contrast, were more likely to say that they had trouble with accents.", "This does compare ages, but on another reason, and noise is the subject of the paragraph."),
      ("About half of the people who use captions said that they want to catch every word.", "It gives a further reason, again for caption users of every age.")],
     "It takes the same reason, noise, and shows that it matters more to younger people."),
    ("org", "How are paragraphs 2 and 3 related to each other?",
     "They give separate causes for the habit described in paragraph 1.",
     [("Paragraph 3 gives an example of the cause stated in paragraph 2.", "Poor sound is not an example of watching in a noisy place."),
      ("Paragraph 3 describes the effects of the habit explained in paragraph 2.", "Both paragraphs are about why the habit began, not what it leads to."),
      ("Paragraph 3 raises an objection to the cause stated in paragraph 2.", "It adds to that cause; “as well” says so.")],
     "“One reason is where we watch,” says paragraph 2; “The sound itself has changed as well,” says paragraph 3."),
    ("rev", "Which replacement for sentence 13 best completes the comparison begun in sentence 12?",
     "Now a small microphone hidden in a collar lets them speak as softly as they would at home.",
     [("Now they mumble, and nobody on the set seems to have the nerve to tell them to speak up.", "The joke blames the actors and drops the comparison of microphones."),
      ("Now many actors would rather speak the way that people speak in ordinary life.", "It is about what actors prefer and leaves the comparison of microphones unfinished."),
      ("Now they are allowed to mumble in a way that actors in the older movies never were allowed to.", "It repeats the draft’s own words at greater length and explains nothing.")],
     "Sentence 12 is about a microphone over the set, so the sentence that answers it should say where the microphone is now."),
    ("aud", "The draft is to be reprinted in a magazine for retired people. Which addition to paragraph 2 would best explain the noise through an experience that those readers are likely to have had?",
     "Imagine following a ball game on the radio while someone runs a vacuum cleaner in the room.",
     [("On a full bus, the engine and the other passengers cover most of what a phone can play.", "This is clear and true, but it explains the noise by the very experience these readers may lack."),
      ("As everybody knows, a school bus is at its loudest by the middle of the afternoon.", "These readers may not know it, and it leaves out what it is like to listen there."),
      ("The speaker in a phone is so small that it cannot fill a room the way a television can.", "A fact about phones does not tell these readers what it is like to miss half of the words.")],
     "It explains the problem through an experience that the new readers are likely to have had."),
    ("org", "The writer is thinking of moving sentence 20 to the very end of the draft and rewording it as “My father turned them on last month for a show set in Scotland.” The best reason for the change is that it would",
     "close the essay by returning to the father introduced in paragraph 1",
     [("give the draft its strongest evidence that most adults prefer captions", "One father and one show prove nothing about most adults."),
      ("introduce a further reason for young people to turn captions on", "The father’s show is not a reason for anyone young."),
      ("keep readers from noticing the point that is granted in sentence 17", "A writer gains nothing by hiding a concession that has been answered.")],
     "The draft opens with his complaint. Ending on his own use of captions completes that story and carries the point."),
])

_d("siren", "medium", "Who Answers the Siren", """
(1) When the siren goes off in Easton Falls, nobody is sitting in the firehouse. (2) The people who answer it are a plumber, two teachers, a dairy farmer and Ms. Duarte, who runs the insurance office next to the bank. (3) They are volunteers, like about two-thirds of the firefighters in this country. (4) There used to be more of them. (5) Volunteers are important to a town like ours.

(6) According to the National Volunteer Fire Council, the number of volunteer firefighters in the United States fell from nearly 900,000 in 1984 to about 635,000 in 2023. (7) In Easton Falls there were thirty-one on the roster when Ms. Duarte joined in 2004. (8) Now there are fourteen. (9) The town has gained about six hundred people in the same years.

(10) It is easy to say that people have become selfish. (11) I interviewed Ms. Duarte for this essay, and she does not think so. (12) When she joined, the training took a few weekends. (13) The course that new members take now is 160 hours long, and it is given in a town forty miles away. (14) Ms. Duarte does not want the course shortened, because a room full of synthetic furniture burns much faster than the rooms she grew up in. (15) Many people work two jobs.

(16) The town could do three things. (17) It could pay for gas and a babysitter on training nights. (18) It could ask the county to hold the course here one year in three. (19) It could take a few hundred dollars off a volunteer’s property tax, as some towns in Connecticut and New York do. (20) Some people will say that we cannot afford any of this. (21) A paid department would cost much more.

(22) Ms. Duarte has answered eleven hundred calls, and she told me that she wants to stop in five years. (23) I am going to sign up when I turn eighteen, but fourteen people is not enough, and one more will not fix it.
""", [
    ("evi", "Which choice would best replace sentence 5 as the thesis of the draft?",
     "If the town wants the siren answered in ten years, it must make volunteering easier to do.",
     [("If more people were willing to give up their time, the town would not have this problem.", "Paragraph 3 argues that willingness is not what is missing."),
      ("Volunteers deserve our thanks for the hard and dangerous work that they do without pay.", "This is true, but the draft asks the town to act, not to give thanks."),
      ("The town should replace its volunteers with a paid department before it is too late.", "Sentence 21 treats a paid department as the costlier choice.")],
     "It states the danger that paragraph 2 documents and points to the measures in paragraph 4."),
    ("rev", "Which is the most effective way to combine sentences 7 and 8?",
     "In Easton Falls there were thirty-one on the roster when Ms. Duarte joined in 2004; now there are fourteen.",
     [("In Easton Falls there were thirty-one on the roster when Ms. Duarte joined in 2004, now there are fourteen.", "Both halves could stand alone, so a comma between them is not enough."),
      ("In Easton Falls there were thirty-one on the roster when Ms. Duarte joined in 2004, so now there are fourteen.", "“So” makes the old number the cause of the new one."),
      ("With thirty-one on the roster when Ms. Duarte joined in 2004, and in Easton Falls only fourteen now.", "This has no main verb, so it is not a complete sentence.")],
     "The semicolon puts the two numbers next to each other and leaves the drop to speak for itself."),
    ("aud", "The writer wants readers who hold the opinion mentioned in sentence 10 to keep reading. Which version of the sentence is best for that purpose?",
     "It is natural to wonder whether people are simply less willing to help than they once were.",
     [("It is understandable that people blame selfishness, since nobody has told them the real reason.", "It sounds kind but tells these readers that they are wrong before giving them a reason."),
      ("It is well known that people today are a great deal more selfish than their grandparents.", "This states the opinion as a fact, and the next sentences deny it."),
      ("It is easy to call other people selfish if you have never volunteered for anything yourself.", "It accuses the readers whom the writer wants to persuade.")],
     "It treats the opinion as a fair question, so that the different answer in sentence 11 can be heard."),
    ("org", "Sentence 15 would be more effective if it were moved to follow",
     "sentence 13, where it would explain why so long a course is a burden",
     [("sentence 3, where it would add to the list of the volunteers’ occupations", "Sentence 2 gives each volunteer’s job; two jobs apiece is another matter."),
      ("sentence 19, where it would show why a smaller tax bill would be welcome", "A smaller bill is welcome with one job or two; what a second job takes away is time."),
      ("sentence 21, where it would prove that a paid department is too expensive", "How many jobs people hold says nothing about what a department costs.")],
     "The 160 hours and forty miles matter because people’s time is already full. After sentence 14, the point is stranded."),
    ("org", "Which sentence should replace sentence 16 to make the best transition from paragraph 3 to paragraph 4?",
     "Since the training cannot get much shorter, the town should help people get through it and stay.",
     [("Since people no longer care about their neighbors, the town will have to act alone.", "This is the explanation that paragraph 3 has just rejected."),
      ("There are several other reasons for the decline, and the town should look at them too.", "What follows is a list of remedies, not of reasons."),
      ("The town has solved much harder problems than this one in the years since it was founded.", "It is encouraging but connects neither with the training nor with the proposals.")],
     "The first half gathers up paragraph 3, and the second announces what all three proposals are for."),
    ("rev", "Sentences 17, 18 and 19 all begin with “It could.” Should the writer keep this pattern?",
     "Yes, because it makes the three proposals easy to tell apart",
     [("Yes, because it shows that the writer is unsure of all three", "“Could” presents choices for the town; it does not express doubt."),
      ("No, because no two sentences in a row should begin alike", "There is no such rule, and repetition can be used on purpose."),
      ("No, because sentence 16 has already listed the proposals", "Sentence 16 gives their number, not what they are.")],
     "The matching openings mark off one proposal from the next, and they fit the promise of “three things.”"),
    ("evi", "Which addition after sentence 21 would do most to support it?",
     "Marsden, a town of our size, spends $940,000 a year on a paid crew of eight.",
     [("Paid firefighters have more hours for training than people who hold other jobs.", "This may be true, but the claim is about cost."),
      ("A paid crew would need salaries, health insurance and somebody on duty all night.", "It names what would cost money but no amount, so readers still cannot compare."),
      ("Property taxes in Easton Falls have not gone up for the last three years.", "It tells us about the town’s taxes, not about what a department would cost.")],
     "It gives a figure for a comparable town, so readers can set it beside gas money and a small cut in taxes."),
    ("aud", "What is the main effect of ending the draft with sentences 22 and 23?",
     "They show that good will, the writer’s included, is not enough by itself.",
     [("They give readers a new reason to lower the taxes that volunteers pay.", "Taxes are not mentioned here; the sentences are about how few people there are."),
      ("They assure readers that younger volunteers will soon fill the empty places.", "The writer offers to fill one place and says that it is too little."),
      ("They remind readers to thank the volunteers who have served the longest.", "Thanks are deserved, but the last sentence is about what one more volunteer cannot do.")],
     "The writer will join and still says that “one more will not fix it.” That leaves the town to act, which is what the draft asks for."),
])

_d("returns", "medium", "The Real Price of a Free Return", """
(1) I bought three pairs of the same boots last fall. (2) I knew that I would send two of them back. (3) The website almost invited me to, because returns were free. (4) There is even a name for what I did, “bracketing,” and it turns out that a lot of people do it. (5) It is a problem.

(6) The National Retail Federation estimated that shoppers would return $890 billion worth of goods in 2024, or nearly 17 percent of everything sold. (7) That is a very big number. (8) Each of my boxes had to ride in a truck to a warehouse, where somebody opened it and looked at the soles and decided what to do with it. (9) Some returned goods go back on the shelf. (10) Others are sold cheaply in bulk, and some just get thrown away.

(11) None of this is free. (12) Stores pay for it, and then they raise prices to cover it. (13) My friend Dani keeps pretty much everything that she buys. (14) She is helping to pay for my two extra pairs.

(15) They want us to think of a free return as a favor, but it also gets us to order more than we need. (16) I am not saying that every return should cost money. (17) If somebody gets sent a broken lamp, they should be able to send it back for nothing. (18) But a store could charge a few dollars for each extra pair, and spend some of that money on better size charts. (19) Then the people who cause the cost would be the ones paying it, which seems fair to me even though I am one of them.

(20) I finally measured my feet in October. (21) I should have done that first.
""", [
    ("rev", "Which is the most effective way to combine sentences 1 and 2?",
     "I bought three pairs of the same boots last fall, knowing that I would send two of them back.",
     [("I bought three pairs of the same boots last fall, I knew that I would send two of them back.", "This runs two complete sentences together with only a comma."),
      ("Buying three pairs of the same boots last fall, two of them would certainly be sent back.", "The sentence seems to say that the boots did the buying."),
      ("I bought three pairs of the same boots last fall, so I knew that I would send two of them back.", "The plan came first; buying the boots did not cause it.")],
     "“Knowing” makes clear that the returns were planned from the start, which is the point of the opening."),
    ("evi", "Which choice would best replace sentence 5 as the thesis of the draft?",
     "Returns that cost the shopper nothing are paid for by everyone, and stores should charge for the extra ones.",
     [("Returns are something that most shoppers never give a thought to, although it would be better if more of them did.", "It asks for attention but does not say what the writer believes about returns."),
      ("Returns ought to be banned altogether, since they waste fuel, cardboard and the time of warehouse workers.", "Sentences 16 and 17 say that some returns should remain free."),
      ("Returns have grown because so many websites make it hard for a shopper to know which size to order.", "Size charts are one detail of the remedy, not the subject of the whole draft.")],
     "It states the cost shown in paragraph 3 and the change proposed in paragraph 4."),
    ("aud", "The writer wants to replace sentence 7 with one that helps readers grasp the size of the figures in sentence 6. Which choice does so best?",
     "In other words, about one dollar in every six that shoppers spent was handed back.",
     [("In other words, it was $890,000,000,000, a number that takes twelve digits to write.", "Writing out the zeros makes the number longer, not easier to picture."),
      ("In other words, stores lose more on returns than they make by selling their goods.", "Nothing in the figures shows this; five-sixths of the sales were kept."),
      ("In other words, people shopped a great deal more in 2024 than they had the year before.", "The sentence is about what was sent back, and it compares no years.")],
     "Nearly 17 percent is about one-sixth, and a reader can imagine one dollar in six more easily than $890 billion."),
    ("evi", "A reader may ask whether the National Retail Federation is a neutral source. Which addition after sentence 6 would deal with this question best?",
     "The federation speaks for stores, which have reason to stress the cost, so the figure is best read as the stores’ own estimate.",
     [("The federation is a large and well-known group, and its reports are quoted in newspapers and on television every holiday season.", "Being quoted often does not make a source neutral."),
      ("The federation has published figures of this kind for several years now, so this one can be compared with the earlier ones.", "That would help a reader follow a trend, but it does not say whose interest the figure serves."),
      ("The federation has also found that shoppers like free returns and that many of them will not buy from a store without them.", "This is another finding from the same source and leaves the question open.")],
     "It names the interest of the source and tells the reader how far to trust the number, without throwing the number away."),
    ("org", "Which transition would best begin sentence 14 to show its relation to sentence 13?",
     "Even so,",
     [("For example,", "Paying for someone else’s boots is not an example of keeping what she buys."),
      ("In other words,", "The two sentences say different things."),
      ("Likewise,", "The point is a surprise, not a likeness.")],
     "She returns nothing, and one would expect her to pay nothing for returns. The sentence says that she does."),
    ("rev", "In sentence 12, “it” appears twice and is not clear. Which revision is most exact and best suited to the tone of the draft?",
     "Stores pay for the trucks and the warehouse work, and then they raise prices to cover the cost.",
     [("Stores pay for it, and then they raise prices in order to cover whatever it was that they paid for.", "The pronoun is still unclear, and the sentence is longer."),
      ("Stores pay for all of these different things, and then they turn around and make us pay for them too.", "“These different things” names nothing, and the ending sounds like a complaint."),
      ("Stores bleed money on the whole sorry business, and then they bleed their customers to make up for it.", "The heated language does not fit a writer who admits to being part of the problem.")],
     "It names what is paid for, using the truck and the warehouse of sentence 8, and it keeps the draft’s even tone."),
    ("org", "Which sentence, added at the beginning of paragraph 4 (before sentence 15), would link it best to paragraph 3?",
     "If free returns cost so much, why do stores offer them?",
     [("There are several other costs that ought to be mentioned.", "Paragraph 4 is about the stores’ motive and a remedy, not more costs."),
      ("My friend Dani does not shop on the internet very often.", "It stays with Dani and does not lead to the stores."),
      ("Stores have been offering free returns for many years now.", "How long they have done it is not taken up.")],
     "The question grows out of the costs in paragraph 3, sentence 15 answers it, and “They” now has a clear meaning: the stores."),
    ("aud", "Which addition after sentence 21 would leave readers with something that they could do themselves?",
     "It takes a ruler, a sheet of paper and about a minute.",
     [("Next time I will probably order two pairs instead of three.", "The writer’s own plan is a weak one, and it asks nothing of readers."),
      ("A better size chart would have told me the same thing.", "That is for the store to provide; readers still have nothing to do."),
      ("Stores will not change unless somebody makes them do it.", "It leaves the matter to someone else.")],
     "The draft ends on measuring one’s feet, and this tells the reader how small a job it is."),
])

_d("keyboard", "hard", "The Pen and the Keyboard", """
(1) Ms. Abara has banned laptops from her history class, and she has a study to back her up. (2) In 2014 two psychologists, Pam Mueller and Daniel Oppenheimer, reported that students who took notes by hand did better on certain questions about a lecture than students who typed. (3) The article was called “The Pen Is Mightier Than the Keyboard,” and it has been quoted in a great many syllabuses since. (4) I think that Ms. Abara should also read what happened next.

(5) What happened next is that another team repeated the experiment. (6) In 2021 Heather Urry and her colleagues at Tufts University published the results of a close copy of the first study, with about twice as many students. (7) The typists wrote down more words, and more of them word for word, just as the first study had said. (8) The writers did no better on the quiz. (9) When the team combined its results with those of similar studies, the difference between the two groups was too small to rule out chance. (10) Science is always changing.

(11) None of this proves that laptops are harmless. (12) The students in these studies were watching a recorded lecture as part of an experiment. (13) That is not my experience of a laptop in fourth period. (14) I have watched a classmate buy shoes while the rest of us discussed the causes of the First World War. (15) If the ban is really about shoes, Ms. Abara should say so.

(16) That would be a better argument, and it would lead to a better rule. (17) The wireless network could be switched off for the hour. (18) A student who writes slowly, or who has broken a wrist, could go on typing. (19) Everyone else could use whatever they liked, since the evidence does not show that it matters.

(20) In conclusion, there are good arguments on both sides of the issue.
""", [
    ("aud", "The writer hopes that Ms. Abara will take the draft seriously. Which sentence, added after sentence 1, would best serve that aim without weakening the argument?",
     "I have learned more in her class than in any other, and I took my notes there by hand even before the rule.",
     [("She is always willing to listen to us, so I expect that she will agree with me in the end.", "The praise turns into pressure, because it announces her answer for her."),
      ("The rule is probably a good one, and I may well be mistaken about everything that follows.", "It is polite but gives away the case."),
      ("The study is a serious one, and it would take a great deal to show that it was wrong.", "It is generous to her evidence, but it makes the work of paragraph 2 harder.")],
     "It shows respect, and it shows that the writer has nothing personal to gain from ending the ban."),
    ("evi", "Suppose that Ms. Abara defends the 2014 study by pointing out that many syllabuses quote it. Which reply would best show the weakness of that defense?",
     "Being quoted often shows that a result is well known, not that it has been confirmed.",
     [("Syllabuses are written by teachers, and teachers are not trained to judge experiments.", "This attacks the people who quote it; some of them may judge experiments very well."),
      ("Many of those syllabuses were probably written before the study had been published.", "A syllabus that quotes the study must be later than the study."),
      ("The study was carried out by psychologists, and Ms. Abara is a teacher of history.", "Psychologists are the right people to study learning, whatever the subject.")],
     "The number of times a finding is repeated is not evidence for it. Only further tests, such as those in paragraph 2, are."),
    ("org", "The writer is thinking of cutting the words “What happened next is that” from sentence 5. Should they be cut?",
     "No, because they carry readers from the end of paragraph 1 to the new study",
     [("No, because they tell readers how long it was before the second study was done", "The date is given in sentence 6; these words do not give it."),
      ("Yes, because the same words should never be used twice so close together", "The repetition is deliberate, and it does a job."),
      ("Yes, because they suggest that the first study was the cause of the second", "They say only that one followed the other, which is true.")],
     "Sentence 4 ends on “what happened next,” and the repeated phrase turns that promise into a link between paragraphs."),
    ("rev", "Which revision of sentence 8 removes a possible confusion?",
     "The students who took notes by hand did no better on the quiz.",
     [("The writers in the study did no better on the quiz.", "A reader may still take “the writers” to be the authors of the study."),
      ("The writers did no better on the quiz than they did.", "“They” makes it less clear who is compared with whom."),
      ("The writers, however, did not do any better on it.", "“It” has now replaced the quiz, and “the writers” are still unexplained.")],
     "After two sentences about teams who wrote up their studies, “the writers” could mean the researchers."),
    ("evi", "Which sentence should replace sentence 10 in order to state a conclusion that the evidence in paragraph 2 supports?",
     "So far, then, the claim that writing by hand helps students to learn has not held up well.",
     [("It is now certain, then, that typing is just as good as writing by hand for every student.", "Failing to find a clear difference does not prove that there is none, let alone for everyone."),
      ("The first study, then, was carelessly done, and its authors should not have published it.", "A result may fail to repeat although the first study was careful."),
      ("Students who write down more words, then, can expect to do worse when they are tested.", "The typists wrote more and did about as well.")],
     "“So far” and “has not held up well” go exactly as far as one repeated study and a set of similar ones allow."),
    ("org", "Which of the following best describes the function of sentence 11?",
     "It keeps paragraph 2 from being taken to prove too much and opens the way to a new point.",
     [("It withdraws the findings reported in paragraph 2 and returns to the position of Ms. Abara.", "The findings stand, and the writer still disagrees with her reason for the ban."),
      ("It states for the first time the claim that the rest of the draft will go on to defend.", "The draft goes on to argue for a different rule, not to defend this sentence."),
      ("It sums up the evidence of the two studies for readers who have found it hard to follow.", "It says what the evidence does not show, and gives no summary.")],
     "It limits the claim about note-taking and turns to distraction, which the studies did not test."),
    ("rev", "The writer wants sentence 13 to sharpen the contrast with sentence 12 and to lead into sentence 14. Which version does so best?",
     "A laptop in fourth period has the whole internet on it.",
     [("My own experience has been different in several ways.", "It announces a contrast and does not say what it is."),
      ("In fourth period the lesson is live and lasts longer.", "This is a real difference, but not the one that sentence 14 goes on to show."),
      ("In fourth period nobody gives us a quiz at the end.", "The quiz was part of the experiment, but it has nothing to do with buying shoes.")],
     "One recorded lecture on one side, the whole internet on the other, and sentence 14 shows what follows."),
    ("aud", "Sentence 20 weakens the draft because it takes no position. Which sentence would be the best replacement?",
     "A rule that ends the shopping and lets the slow writers type is one that she and I could both defend.",
     [("A new study may change all of this again, so it is too soon for anybody to decide what the rule should be.", "The draft has already proposed a rule."),
      ("The studies are on my side, and a teacher of history should be the first to respect the evidence.", "It scolds the reader, and the studies do not settle the matter of distraction."),
      ("A laptop is only a tool, and like every tool it can be used well or badly by the person who holds it.", "This saying could end any essay on the subject and drops the question of the rule.")],
     "It says what the writer supports, joins the two concerns of the draft, and offers Ms. Abara a place in the agreement."),
])

_d("jury", "hard", "Fifteen Dollars a Day", """
(1) The Sixth Amendment promises a person accused of a crime “an impartial jury.” (2) It does not say who will pay the jurors’ rent. (3) In California a juror is paid fifteen dollars a day, beginning on the second day of service. (4) At the state’s minimum wage, that is less than one hour of work. (5) A jury that only some people can afford to sit on is not a jury of the whole community, and the state should pay enough to change that.

(6) Employers in California have to give workers time off for jury duty, but the law does not make them pay for that time. (7) For a salaried engineer this hardly matters. (8) For someone who waits tables, a two-week trial is two weeks without wages. (9) Judges excuse people who can show hardship, and they are right to do so. (10) But every person who is excused makes the jury a little less like the county that it comes from. (11) Jury duty can also be boring.

(12) In 2022 San Francisco tried something. (13) Its “Be the Jury” program paid a hundred dollars a day to jurors with low or moderate incomes who served in criminal trials. (14) After a year, 84 percent of the people in the program said that the money was what had made it possible for them to serve. (15) The program was a success.

(16) A hundred dollars a day costs money, and counties are short of it. (17) But a jury that leaves out a lot of the county is a problem too, even if it does not show up in a budget. (18) I think California should start where San Francisco did, with the jurors who need the money most. (19) I turn eighteen next year, so I could get a jury letter too, and my job would not pay me for those days either.
""", [
    ("aud", "What is the main effect of opening the draft with sentences 1 and 2?",
     "They set a familiar ideal beside a practical matter that it leaves out.",
     [("They tell readers that the draft will deal with the history of the Constitution.", "The amendment is quoted once, and the subject is what jurors are paid today."),
      ("They blame the authors of the amendment for having written it carelessly.", "The tone is dry, but no fault is laid on the authors."),
      ("They suggest that people without money are treated unfairly when they are accused.", "The rent is the jurors’: the draft is about who can afford to serve, not about who is on trial.")],
     "“An impartial jury” is a promise that readers know; “the jurors’ rent” is the problem that the rest of the draft takes up."),
    ("org", "Sentence 11 weakens paragraph 2 mainly because it",
     "turns from who can afford to serve to how it feels to serve",
     [("repeats the point about engineers that is made in sentence 7", "Sentence 7 is about pay; this one is about boredom."),
      ("contradicts the statement that judges excuse some people", "Boredom and excuses for hardship can both exist."),
      ("brings in the San Francisco program before its proper place", "The program first appears in sentence 12.")],
     "Everything else in the paragraph shows how low pay changes the makeup of the jury."),
    ("org", "Which of the following best describes how sentences 9 and 10 work together?",
     "The first approves a practice; the second says what it costs.",
     [("The first makes a claim, and the second takes the claim back.", "The writer still thinks that judges are right to excuse people."),
      ("The first states a rule, and the second gives an example of it.", "Sentence 10 gives a consequence, not a case."),
      ("The first raises a question, and the second supplies the answer.", "Neither of the two sentences asks anything.")],
     "The judges “are right,” and still each excuse leaves the jury “a little less like the county.” The fault lies with the pay, not with the judges."),
    ("rev", "Which replacement for sentence 12 best introduces the paragraph?",
     "In 2022 San Francisco tested a simple remedy: it raised the pay.",
     [("In 2022 San Francisco decided that it had finally had enough.", "The expression is dramatic and does not say what the city did."),
      ("In 2022 San Francisco tried something that it had not tried before.", "“Something” still hides the subject of the paragraph."),
      ("In 2022 San Francisco faced the same problem as many other places.", "It points back to the problem, although the paragraph is about a remedy.")],
     "It names the remedy at once, and the colon delivers it as the answer to the problem in paragraph 2."),
    ("evi", "Which sentence, added after sentence 14, would best acknowledge a limit of this evidence without giving it up?",
     "The figure comes from the city’s own survey, and other counties should test it, but it points to a real need.",
     [("The figure leaves 16 percent who could have served anyway, and some people will call their pay a waste.", "It raises an objection to the program and leaves the objection standing."),
      ("The figure is so high that no one in California needs to study the question of juror pay any further.", "It ignores the limit instead of acknowledging it."),
      ("The figure would have been higher still if the city had paid the jurors two hundred dollars a day.", "This is a guess about something the program did not try.")],
     "A city reporting on its own program is not a neutral source. Saying so, and saying what follows, makes the claim easier to trust."),
    ("evi", "Which revision of sentence 15 is best supported by the evidence that the draft gives?",
     "For most of these jurors, the money made the difference between serving and staying away.",
     [("For most of these jurors, the experience turned out to be better than they had expected.", "They were asked whether the money let them serve, not whether they enjoyed it."),
      ("For the courts of the city, the program led to fairer verdicts and to shorter trials.", "The draft reports nothing about verdicts or the length of trials."),
      ("For the city as a whole, the program saved more money than it cost in its first year.", "The draft does not mention any savings.")],
     "It restates what 84 percent of them said, and claims no more than that."),
    ("rev", "Which revision of sentence 16 is clearest and best suited to the tone of the draft?",
     "Paying jurors a hundred dollars a day would be expensive, and most counties have little to spare.",
     [("A hundred dollars a day would cost a whole lot of cash, and most counties are basically broke.", "The slang does not fit a draft that begins with the Sixth Amendment."),
      ("A hundred dollars a day costs money, and that is something that counties are short of having it.", "The extra “it” makes the sentence ungrammatical."),
      ("The payment of a hundred-dollar daily sum entails an expenditure for which counties lack the means.", "The inflated wording hides a simple point.")],
     "In the draft, “it” might mean the money or the hundred dollars. The revision says plainly what is expensive and for whom."),
    ("aud", "The writer plans to send the draft to a county official who controls the budget. Which addition would best answer the question that this reader is likely to ask first?",
     "An estimate from the court clerk of how many jurors would qualify and what they would be paid",
     [("A letter from a judge about the kinds of people whom she has to excuse every week", "It would show again that the problem is real, which this reader may already accept."),
      ("A comparison of what the neighboring counties pay the people who serve on their juries", "It would show where the county stands, not what the plan would cost."),
      ("A reminder that people in other counties are watching to see what this one decides to do", "This adds pressure, not information.")],
     "Paragraph 4 admits that the plan costs money, and the person who controls the budget will want to know how much."),
])

_d("stars", "hard", "Five Stars", """
(1) An hour after he fixed our dishwasher, the repairman sent my mother a text. (2) It asked her to rate him from one star to five, and it added that anything below a five would count against him with the company. (3) She gave him a five. (4) He had been late, and he had left a puddle, but he was kind about it, and he had told her that he was still paying for his van. (5) Ratings are everywhere now.

(6) A rating is supposed to carry information. (7) When nearly everyone gets a five, a five tells the next customer nothing. (8) It is like a thermometer painted at seventy-two degrees. (9) The only number with any meaning left in it is the one, and a one is mostly given by people who are angry about something. (10) So a system that was built to describe workers describes customers instead.

(11) The usual answer is to tell people to be honest. (12) My mother was being honest. (13) She was answering the question that the company had really put to her, which was whether the man ought to be punished. (14) The company could put different ones, and it could wait a week to do it. (15) Did he come on time? (16) Is it still fixed? (17) Would you have him back? (18) She would have said no, no and yes, and the next customer would have learned three things.

(19) There is something to be said for the stars. (20) They take two seconds, and nobody is going to read a page of essays about dishwashers. (21) A customer with a serious complaint also needs some quick way to make it. (22) But it does not help anybody to get a fast answer to the wrong question.

(23) He is coming back on Friday. (24) The dishwasher is leaking.
""", [
    ("aud", "The details about the repairman in sentence 4 affect readers mainly by",
     "making them sympathize with a rating that proves useless",
     [("showing them that the repairman did not deserve to be paid", "The writer mentions the lateness and the puddle and does not suggest this."),
      ("warning them against companies that send texts to customers", "The text is described in sentence 2; these details are about the man."),
      ("proving to them that the writer’s mother is careless with money", "The rating cost her nothing, and nothing is said about her spending.")],
     "Most readers would have given him a five too. That is why the argument that a five “tells the next customer nothing” catches them."),
    ("evi", "Which choice would best replace sentence 5 as the thesis of the draft?",
     "When a low rating can hurt a worker, ratings stop telling us much about his work.",
     [("Ratings are everywhere now, and most of us no longer notice how often we are asked for one.", "How common they are is not what the draft argues about."),
      ("Ratings should be done away with, because no worker ought to be judged by a stranger.", "Paragraph 3 proposes better questions, not an end to judging."),
      ("Ratings would be fair if customers were only brave enough to say what they really think.", "Paragraph 3 rejects this view: the mother “was being honest.”")],
     "It names the cause (the threat) and the effect (little information) that paragraphs 2 and 3 explain."),
    ("rev", "A reader finds the comparison in sentence 8 hard to follow. Which revision makes its point clearest?",
     "It is like a thermometer that reads seventy-two degrees whatever the weather is.",
     [("It is like a thermometer painted at seventy-two degrees, which is a pleasant temperature.", "The number was chosen only as an example; its comfort is beside the point."),
      ("It is like a thermometer, which can tell you how hot or how cold it is outside.", "A working thermometer is the opposite of what is meant."),
      ("It is like a broken thermometer that gives a different reading every time you look.", "The trouble with the fives is that they are always the same.")],
     "An instrument that never changes measures nothing, and this version says so without making the reader work it out."),
    ("evi", "Which revision of sentence 10 makes the claim easier to defend?",
     "So a system that was built to describe workers often tells us more about the mood of a customer.",
     [("So a system that was built to describe workers describes only customers, and it always will do so.", "“Only” and “always” make the claim harder to defend."),
      ("So a system that was built to describe workers has nothing to do with either workers or customers.", "This contradicts sentence 9, which says that a one shows a customer’s anger."),
      ("So a system that was built to describe workers is of use only to the company that runs it.", "This is a new claim, and nothing in the paragraph is about the company’s use of the ratings.")],
     "“Often” and “more” allow for the ratings that do describe the work, so one good counterexample no longer sinks the claim."),
    ("org", "In paragraph 3, the short sentence 12 functions to",
     "test the usual answer on the case already described",
     [("support the usual answer with an example from the writer’s family", "She was honest and the rating was still useless, so honesty is not the cure."),
      ("change the subject from the customers to the workers whom they rate", "The subject is still the customer and what she was asked."),
      ("repeat in fewer words the information that is given in sentence 3", "Sentence 3 says what she did; this one judges it.")],
     "“Tell people to be honest,” says the usual answer. She was, and the rating told no one anything."),
    ("rev", "The writer has given each question in sentences 15 to 17 a short sentence of its own. The effect is to",
     "let readers hear how easy they would be to answer",
     [("show that the writer cannot decide which question is best", "All three are wanted, and sentence 18 answers all three."),
      ("show that the writer expects the answers to be favorable", "Two of the three answers in sentence 18 are “no.”"),
      ("make the questions sound hostile toward the repairman", "They are neutral, and she would have him back.")],
     "Each can be answered in a word, and sentence 18 does just that: “no, no and yes.”"),
    ("org", "What is the relation of paragraph 3 to paragraph 2?",
     "It traces the defect explained in paragraph 2 to its cause and suggests a repair.",
     [("It shows that the defect explained in paragraph 2 is found in other businesses.", "The only business in the draft is the one that fixes dishwashers."),
      ("It denies that the defect explained in paragraph 2 does any real harm.", "The writer takes the defect seriously enough to propose new questions."),
      ("It gives a second example of the defect explained in paragraph 2.", "It returns to the first example, the mother’s five.")],
     "Paragraph 2 shows that the stars say nothing; paragraph 3 blames the question behind them and offers three others."),
    ("aud", "A classmate suggests cutting sentences 23 and 24 and ending with sentence 22. What is the best reason to keep them?",
     "They return to the opening scene and let the facts judge the mother’s rating.",
     [("They supply the evidence that most repairmen do careless work.", "One leak proves nothing about repairmen in general, and the draft makes no such claim."),
      ("They answer the point in favor of stars that is raised in paragraph 4.", "Sentence 22 has already answered it."),
      ("They explain why the mother ought to have given a lower rating at once.", "The leak came later, and the draft blames the question, not the mother.")],
     "The man who got a five has to come back. The reader draws the conclusion without being told."),
])


# ---- four questions on openings, endings and audience for each short draft of lang_writing ----------------
SHORT_AUD = {
    "The Tool Library": [
        ("aud", "The paragraph is to appear in the town’s newsletter. Which sentence, added after sentence 7, would be most useful to those readers?",
         "It is open on Saturdays, and any resident with a library card may join.",
         [("It is one of many projects that have been started in our town over the years.", "It gives a neighbor who is interested nothing to act on."),
          ("It is a good example of what economists have called the sharing economy.", "The term may impress, but it does not help someone who wants to borrow a saw."),
          ("It was the idea of two retired carpenters, who still look after the tools.", "The history is pleasant, but it does not help someone who wants to borrow a saw.")],
         "Readers who live in the town can go there, so they need to know when it is open and who may join."),
        ("aud", "Which opening, placed before sentence 1, would best reach readers who already own plenty of tools?",
         "When did you last use the drill in your closet?",
         [("Tools have been important to people for thousands of years.", "It is true of everyone and asks nothing of this reader."),
          ("Not everybody can afford to buy a drill and a ladder.", "It is true, but it is about people who do not own tools."),
          ("This paragraph will discuss the subject of tool libraries.", "It announces the topic without giving a reason to care about it.")],
         "The question sends these readers to their own closets, where the paragraph’s argument is waiting for them."),
        ("aud", "Which final sentence would best turn the paragraph into an invitation?",
         "Before you buy your next saw, come and see whether we already have one.",
         [("Before you buy your next saw, remember how little you used the last one.", "It is a good reason not to buy, but it does not tell the reader where to go."),
          ("Before there were tool libraries, people had to buy every saw they needed.", "It looks back and asks nothing of the reader."),
          ("Before long there will be tool libraries in most of the towns in this state.", "A prediction about other towns does not invite anyone to this one.")],
         "It speaks to the reader at the moment when the library would be useful and says what to do."),
        ("aud", "The writer wants sentence 10 to calm people who are thinking of giving a tool to the library. Which detail, added to it, would do so best?",
         "and mends or replaces anything that has been damaged",
         [("and has been retired from his regular work since the spring", "His free time does not tell them what will happen to their tools."),
          ("and enjoys talking to the people who come in with a question", "It is pleasant to know, but the worry is about damage."),
          ("and writes down who borrowed each tool and for how long", "A record shows who had the tool, not what happens if it comes back broken.")],
         "People who give a tool want to know that it will be looked after, and this says how."),
    ],
    "Phone-Free Lunch": [
        ("aud", "The writer decides to send the paragraph to the principal. Which addition would best suit this reader?",
         "The boxes cost nothing, since the art room lent them, and one teacher was enough to watch the door.",
         [("Several other schools have tried something of this kind, and the results have not been the same everywhere.", "It raises a question about other schools and gives the principal nothing to use at this one."),
          ("Principals never seem to ask students what they think, so this is a chance to do something different.", "It criticizes the person whose agreement is needed."),
          ("Phones first became common in schools long before any of the students at our school were in one.", "The history of phones does not help anyone decide about lunch.")],
         "A principal has to think about money and staff, and this answers both questions before they are asked."),
        ("aud", "Which sentence, added after sentence 9, would do most to show students who dislike the plan that the writer understands them?",
         "After three hours of classes, I also want twenty unplanned minutes.",
         [("Of course, some people will complain about any change that a school tries to make.", "It treats their objection as a bad habit."),
          ("Then again, students have a great deal of free time once the school day is over.", "It argues with them at once instead of showing understanding."),
          ("Some of them said this to me in the hall, and others wrote it on the box.", "It reports the complaint again without saying whether the writer feels its force.")],
         "The writer admits to wanting the same thing, which gives those readers a reason to hear sentence 10."),
        ("aud", "The writer adds a last sentence for readers of the school paper. Which choice ends the paragraph most effectively?",
         "By Friday the loudest thing in that room was people talking, and I would like to hear it again.",
         [("In conclusion, phones have both good points and bad points, as most inventions do.", "It drops the writer’s position in the last line."),
          ("Phones are useful, and nobody is saying that students should give them up altogether.", "It is a fair limit, but the paragraph then ends on what the writer is not saying."),
          ("Students should put their phones in a box at the cafeteria door, as I said before.", "It repeats sentence 2 and adds nothing.")],
         "It returns to the sound of the room in sentence 4 and leaves the reader with what the plan did."),
        ("aud", "Parents will read the paragraph too, and some want their children to be reachable at all times. Which addition would answer them best?",
         "A parent could call the office at any time, and twice that week it sent a runner to the cafeteria.",
         [("Students could still use their phones before school, after school and between classes.", "It says when students could call home, not how a message would reach them at lunch."),
          ("Parents managed without phones for a very long time, and most of their children turned out all right.", "It waves the worry away, and says nothing about an emergency at this school."),
          ("Parents can be sure that a week without phones at lunch did no harm to anyone who took part in it.", "They want to know how a message would get through, not only that all was well.")],
         "It names the arrangement and shows that it worked, which is what a worried parent needs to hear."),
    ],
    "When the Paper Closed": [
        ("aud", "Which opening, placed before sentence 1, would best reach readers who never read the Courier and may not miss it?",
         "The first thing to go up after our newspaper closed was the price of water.",
         [("The Harlow Courier was a newspaper that I am sure you all remember.", "These readers may not remember it, and nothing here tells them why it matters."),
          ("The Courier won two state prizes in the last ten years before it closed.", "The prizes matter to people who valued the paper, not to people who never read it."),
          ("The people who never read our newspaper are the ones who let it close.", "Blame is a poor way to begin with the readers one hopes to win.")],
         "Everyone pays for water, so even people who never opened the paper have a reason to go on reading."),
        ("aud", "Which sentence, added after sentence 6, would show readers who rely on social media that the writer takes them seriously?",
         "I learned of last month’s flood from a neighbor’s post before any reporter had the story.",
         [("I still look there first when I want to know about a lost dog or a yard sale.", "It takes social media seriously only for small things, and these readers would notice."),
          ("I could name a dozen rumors that started there and turned out to be completely false.", "It attacks what they rely on before granting anything."),
          ("I suppose that it is better than nothing for people who will not read anything longer.", "The faint praise is really an insult.")],
         "A real case in which a post was useful is a fair concession, and it leaves room for “Posting is not reporting.”"),
        ("aud", "Which addition would make sentence 10 more persuasive to taxpayers who worry about the cost?",
         "One reporter’s salary would cost each household nine dollars a year, less than the last rise in its water bill.",
         [("One reporter’s salary is not very much money when you think about all the other things that a town pays for.", "It asks them to take the cost on trust."),
          ("One reporter could never do all the work that was done by the staff of the Courier in its best years.", "This gives them a reason to doubt the plan."),
          ("One reporter’s salary would be paid back many times over by the money that the town would save on other things.", "It promises a saving without saying where the saving would come from.")],
         "It puts the cost in terms that a household can compare, and the comparison recalls sentence 3."),
        ("aud", "What does the mention of “comics and crossword puzzles” (sentence 9) risk doing to readers who are nearly persuaded?",
         "Reminding them of a side of newspapers that no town would pay to save",
         [("Making them wonder whether the writer has ever worked for a newspaper", "Knowing about comics does not call for having worked there."),
          ("Giving them a reason to believe that social media is more reliable", "Puzzles have no bearing on which source reports more truly."),
          ("Persuading them that the paper closed because of its entertainment", "The paragraph gives no cause for the closing, and this sentence does not suggest one.")],
         "The case for public support rests on the water board and the dull meetings. Puzzles make a newspaper sound like a pastime."),
    ],
    "Shade on Mercer Avenue": [
        ("aud", "Which addition after sentence 2 would best help members of the city council who have never walked down Mercer Avenue in July?",
         "At the Mercer Avenue bus stop, people line up in the shadow of a signpost.",
         [("At the other end of the city, the pavement was just as hot on the day that I measured it.", "It widens the problem but takes these readers away from the street they are asked to picture."),
          ("At that time of year, the sun does not set until after eight.", "It says that the day is long, not what the heat is like to stand in."),
          ("At night, both of the streets are a good deal cooler than that.", "The argument is about the afternoon.")],
         "People standing in a strip of shadow as narrow as a pole make the heat visible to someone who has not felt it."),
        ("aud", "The writer wants to acknowledge that the critics and the writer share a goal. Which sentence, added after sentence 5, does this best?",
         "They want what I want, which is that nobody on Mercer Avenue should collapse from the heat.",
         [("They want relief for people this summer, and the new trees could not give it to anyone for years.", "This states their case fairly, but as a difference, not as a goal that both sides share."),
          ("They want a great deal more than the city can afford to give to a single street this year.", "This sets them against the city and does not join them to the writer."),
          ("They want the money, and so do the people who are in favor of planting trees along the street.", "Both sides wanting the money is the quarrel, not a common goal.")],
         "Once the shared purpose is clear, the question is only which plan serves it better."),
        ("aud", "Council members will read the paragraph just before they vote. Which revision of sentence 9 suits that occasion best?",
         "I ask the council to approve the trees tonight and let the ten years begin.",
         [("I ask the council to plant trees on every street in the city that has no shade.", "It asks for far more than the plan that is up for a vote, and gives them a reason to refuse."),
          ("I ask the council to think about the question again at some time in the future.", "Delay works against the point about ten years."),
          ("I ask the council to explain why Linden Street has trees and Mercer Avenue does not.", "It is a fair question, but an explanation is not what the council is about to vote on.")],
         "It asks for the act that they are about to perform and uses the ten years as a reason for haste."),
        ("aud", "Some readers will ask what happens during the ten years before the trees give shade. Which addition after sentence 8 would answer them best?",
         "Until then, canvas awnings over the two bus stops would cost a small part of the same budget.",
         [("Until then, people on Mercer Avenue will have to go on managing as well as they always have.", "It tells these readers that nothing will be done."),
          ("Until then, critics will no doubt go on saying that the money should have been spent elsewhere.", "It turns to the critics and leaves the question open."),
          ("Until then, the trees will be growing a little taller and a little wider with every summer.", "Growing trees are still not shade, which is what was asked.")],
         "It meets the weakest point of the plan with something practical, so the ten years no longer count against it."),
    ],
    "Open Books": [
        ("aud", "The paragraph is written for teachers. Which opening, placed before sentence 1, would most likely make them willing to hear the criticism in it?",
         "Every teacher I know has wondered, while grading, what an exam really measures.",
         [("Every teacher I know was once a student who had to learn things by heart.", "It recalls the teachers’ own past and does not lead to the question of what an exam measures."),
          ("Every student I know would rather have a book open than closed during an exam.", "It suggests that the argument is only about what students would like."),
          ("Every school I know of gives exams of one kind or another during the year.", "It is true and gives no reason to go on.")],
         "It credits teachers with the very doubt that the paragraph raises, so the criticism comes from inside their own work."),
        ("aud", "Which sentence, added after sentence 10, would best show teachers that the writer has considered what the change would ask of them?",
         "The first year would be hard, and departments could share the work of writing the questions.",
         [("The best teachers already spend a great many hours on their exams and will not mind the change.", "It implies that anyone who does mind is not among the best."),
          ("The difficulty of writing exams has been discussed by experts in education for a very long time.", "It mentions the problem without weighing it."),
          ("The students would have to work harder as well, and nobody seems to be worrying about them.", "It turns away from the teachers’ concern.")],
         "It admits the burden and offers a way of making it lighter."),
        ("aud", "Why might the examples in sentences 3 to 5 be especially effective with an audience of teachers?",
         "They show that skilled people, once students themselves, check sources as part of good work.",
         [("They show that the professions ask more of people than schools ask of students.", "The examples describe how professionals work and make no comparison with schools."),
          ("They show that teachers in the past made students learn far too much by heart.", "The examples are about working adults, not about past lessons."),
          ("They show that professional examinations are always taken with books open.", "The people described are at work, not taking an examination.")],
         "Teachers want their students to do well at such work, and in each case doing it well includes looking something up."),
        ("aud", "The writer thinks of ending with the sentence “Closed-book exams are a waste of everyone’s time.” This would be a poor choice for the intended readers mainly because it",
         "dismisses what many of them do and claims more than the paragraph shows",
         [("introduces open-book exams before the readers have been told about them", "Open-book exams are the subject from the beginning."),
          ("repeats, in nearly the same words, the claim made in sentence 2", "Sentence 2 says that such exams test recall, which is a narrower and milder claim."),
          ("leaves the readers unsure which kind of exam the writer prefers", "The writer’s preference would be all too clear.")],
         "The paragraph argues that such exams test the wrong skill, not that they are worthless, and its readers are the people who give them."),
    ],
    "Who the Sidewalk Is For": [
        ("aud", "How does the first sentence prepare readers for the argument?",
         "It asks them to see a familiar object as a kind of statement.",
         [("It assures them that the writer has no quarrel with the city.", "The argument that follows is a criticism of cities that remove benches."),
          ("It gives them the facts that they will need about benches.", "It gives a way of looking at benches, and no facts."),
          ("It warns them that most cities dislike their own residents.", "“Its opinion” might be good or bad; sentence 2 describes a city that trusts people.")],
         "If a city “reveals its opinion” in its benches, then their number and design can be read as evidence, and the next sentences read them."),
        ("aud", "The writer wants shop owners, who often ask for benches to be removed, to consider the argument. Which addition after sentence 8 would best reach them?",
         "Some of the people on that bench are customers, resting before they come in.",
         [("Some of the people on that bench have no other place to sit on a hot afternoon.", "This may move many readers, but it does not touch the shop owners’ own interest."),
          ("Some of the cities that removed their benches have put planters in their place.", "It is a fact about design and does not touch the shop owners’ interest."),
          ("Some of the finest benches in the country are the work of well-known designers.", "This has nothing to do with whether shop owners should want one.")],
         "It connects the bench with what shop owners care about, and it is kinder than telling them that they are wrong."),
        ("aud", "By writing “They note, correctly, that a bench can attract loitering,” the writer mainly affects readers by",
         "showing that the officials’ reason has been heard before it is questioned",
         [("suggesting that the officials have won the argument about the benches", "The next sentence begins with “But” and takes up their word."),
          ("proving that people who sit on benches are likely to be breaking the law", "The writer goes on to say that loitering is only being somewhere without spending money."),
          ("hinting that the officials are correct about nothing else that they say", "The tone is fair, and nothing of the kind is implied.")],
         "The one word “correctly” grants the fact, so the reader is ready for the writer’s different view of what it means."),
        ("aud", "Which sentence, added after sentence 11, would end the paragraph by asking city officials for something definite?",
         "Put back one bench for each that was taken, and watch for a month who sits there.",
         [("Officials everywhere should think more deeply about what it means to be a city.", "It asks for thought in general, and nothing that anyone could do or check."),
          ("I will leave it to others to say what the city ought to do about its benches.", "It gives up just where a request is wanted."),
          ("The city should make sure that its benches say what it really wants them to say.", "It is a neat echo of sentence 1, but officials could agree with it and do nothing.")],
         "It names an act, a number and a length of time, and lets the officials judge by what they see."),
    ],
}
