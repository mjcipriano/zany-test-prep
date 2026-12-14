"""Fifteen more reading passages (set 4), each with the usual five questions.

These are written to read like the excerpts the tests actually use: reported
science and history with real names, dates and figures, an argument with a
voice and a concession, and short fiction that stops without a moral. No
passage ends on a summing-up aphorism. Facts were checked against what is
generally reported (Wald's survivorship memos, Leavitt 1912, Snow 1855,
Maguire 2000 and 2011, Goldgar 2007, Weir et al. 2002 and Rutz et al. 2016,
Dunster et al. 2018); where a popular version of a story is doubtful, the
passage says so.
"""
from __future__ import annotations


def q(prompt, right, right_note, wrong, why):
    """A question spec in the shape ``passages._reading_q`` expects."""
    return (prompt, [right] + [w for w, _ in wrong], 0, ["Correct. " + right_note] + [n for _, n in wrong], why)


MAIN = "Which choice best states the main idea of the passage?"
STRUCTURE = "Which choice best describes the overall structure of the passage?"

PASSAGES4 = [
    {
        "id": "wald_planes", "title": "Where the Holes Weren't",
        "text": (
            "During the Second World War, the American military put a practical question to a group of "
            "statisticians at Columbia University. Bombers were coming back from missions over Europe with "
            "bullet holes clustered in the wings, the tail, and the middle of the fuselage. Armor is heavy, and "
            "a plane can carry only so much of it. Where should it go? The officers' answer was the obvious one: "
            "put it where the planes were getting hit. Abraham Wald, a mathematician who had left Austria in "
            "1938, disagreed. The holes, he pointed out, had been counted only on aircraft that made it home. A "
            "bomber could evidently take a good many hits to the wings and still fly. What the tallies could not "
            "show were the planes struck in the engines, because those planes were mostly at the bottom of the "
            "Channel or scattered across occupied France. Wald's recommendation was to armor the places where "
            "the returning bombers were clean."),
        "main_idea": q(MAIN,
            "Wald saw that damage on returning bombers marked where a plane could survive a hit, so armor belonged elsewhere.",
            "The passage turns on Wald's point that the counted planes were the survivors.",
            [("Wald persuaded the military that bombers needed far more armor than they had been carrying.",
              "The passage says armor was limited by weight; the question was where to put it, not how much."),
             ("Wald showed that bullet holes in the wings and tail were the main reason bombers were lost.",
              "He argued the reverse: planes hit there were the ones that came back."),
             ("Wald's group at Columbia counted bullet holes more accurately than the officers had done.",
              "The counts are not disputed; what he questioned was which planes had been counted.")],
            "The officers read the holes as weak points; Wald read them as places a plane could be hit and still return."),
        "inference": q("It can reasonably be inferred from the passage that bombers hit in the engines",
            "usually did not return, which is why such damage rarely appeared in the tallies",
            "The passage says those planes were in the Channel or in France, not back at base.",
            [("were repaired so quickly that their damage was never added to the tallies",
              "Nothing suggests quick repairs; the planes are described as lost."),
             ("were hit far less often than bombers struck in the wings or the tail",
              "The passage gives no reason to think engines were hit less often, only that those planes were not counted."),
             ("already carried more armor around the engines than anywhere else",
              "Wald recommends adding armor there, which implies it was lacking.")],
            "Planes hit in the engines are missing from the data because they are missing altogether."),
        "structure": q(STRUCTURE,
            "It poses a practical problem, gives the obvious answer, and then shows what that answer overlooked.",
            "Problem, the officers' answer, then Wald's correction.",
            [("It describes a wartime invention and then lists the missions on which it was used.",
              "No invention or list of missions appears."),
             ("It compares two statisticians' careers and explains why one became better known.",
              "Only Wald is discussed, and the subject is one argument, not a career."),
             ("It states a mathematical rule and then works through a numerical example of it.",
              "There is no formula or worked calculation in the passage.")],
            "The passage is built around the reversal of an answer that seemed obvious."),
        "wic": q("As used in the last sentence, the word “clean” most nearly means",
            "free of bullet damage", "The clean places are those without holes.",
            [("recently washed", "Nothing in the passage concerns washing aircraft."),
             ("morally blameless", "The word describes parts of an airplane, not conduct."),
             ("simple in design", "Design is not at issue; the contrast is with places that had holes.")],
            "“Clean” is set against the places where holes clustered."),
        "evidence": q("Which detail from the passage best supports the claim that the officers were reasoning from incomplete information?",
            "the statement that the holes had been counted only on aircraft that made it home",
            "This names exactly what was missing from the officers' data.",
            [("the statement that armor is heavy and a plane can carry only so much of it",
              "This explains why the question mattered, not what the data lacked."),
             ("the statement that Wald was a mathematician who had left Austria in 1938",
              "His background does not show that the data were incomplete."),
             ("the statement that the bullet holes were clustered in the wings and the tail",
              "This is the information the officers had, not what they were missing.")],
            "The gap in the data is the planes that never came back."),
    },
    {
        "id": "leavitt", "title": "Thirty Cents an Hour",
        "text": (
            "Henrietta Leavitt was hired by the Harvard College Observatory to do work the astronomers there "
            "considered clerical. For about thirty cents an hour she examined glass photographic plates and "
            "recorded how bright each star appeared. The women who did this were called computers. They were "
            "not, as a rule, allowed to operate the telescopes. Leavitt's assignment was variable stars, ones "
            "that brighten and dim on a regular schedule, and by 1912 she had noticed something in a batch of "
            "them from the Small Magellanic Cloud. The brighter the star, the longer it took to complete a "
            "cycle. Since every star in the cloud lies at roughly the same distance from Earth, a star that "
            "looked brighter really was brighter. This meant that an astronomer could time a star's pulse, work "
            "out how luminous it truly was, compare that with how faint it appeared, and calculate how far away "
            "it must be. Edwin Hubble did exactly this in the 1920s, with a variable star in Andromeda, and "
            "found that it lay far outside our own galaxy. Leavitt had died of cancer in 1921. A Swedish "
            "mathematician who wrote to nominate her for a Nobel Prize in 1925 had not heard."),
        "main_idea": q(MAIN,
            "While doing work regarded as clerical, Leavitt found a pattern in variable stars that let astronomers measure great distances.",
            "The passage pairs her low standing with the reach of what she found.",
            [("Leavitt left the Harvard observatory because women there were not allowed to use the telescopes.",
              "The passage never says she left; she made her discovery there."),
             ("Hubble discovered that brighter variable stars take longer to complete a cycle than fainter ones.",
              "That relationship was Leavitt's finding; Hubble applied it."),
             ("Leavitt proved that the Andromeda galaxy lies far beyond the edge of the Milky Way.",
              "Hubble reached that result, using her method, after her death.")],
            "Her finding turned a star's timing into a measure of its distance."),
        "inference": q("The passage suggests that Leavitt's pattern could be trusted because the stars she compared",
            "were all about equally far away, so differences in apparent brightness were real differences",
            "The passage says equal distance meant a star that looked brighter was brighter.",
            [("had each been photographed with the same telescope on the same night",
              "The passage says nothing about when or with what instrument the plates were made."),
             ("were the brightest stars visible anywhere in the southern sky",
              "No claim is made about how they rank against other stars."),
             ("had already had their distances measured by other astronomers",
              "Had the distances been known, her method would not have been needed.")],
            "Equal distance removes the usual doubt about whether a faint star is dim or merely far."),
        "structure": q(STRUCTURE,
            "It describes a researcher's modest position, explains her discovery and its use, and ends with how little she was recognized.",
            "Position, discovery, application, and then the belated letter.",
            [("It lays out a debate between two astronomers and then declares which of them was right.",
              "Leavitt and Hubble are not shown disagreeing."),
             ("It gives step-by-step instructions for measuring the distance to a variable star.",
              "The method is summarized in a sentence, not taught as a procedure."),
             ("It traces the history of the Harvard observatory from its founding to the 1920s.",
              "The observatory is only the setting for one person's work.")],
            "The passage frames a major result with the circumstances of the person who produced it."),
        "wic": q("As used in the passage, the word “pulse” most nearly refers to a star's",
            "regular cycle of brightening and dimming", "Timing the pulse means timing one full cycle.",
            [("sudden and violent explosion", "These stars vary on a schedule; they do not explode."),
             ("steady motion across the sky", "The passage concerns changes in brightness, not position."),
             ("average surface temperature", "Temperature is never mentioned.")],
            "The pulse is the repeating change she measured."),
        "evidence": q("Which detail from the passage best supports the claim that Leavitt's work was undervalued in her lifetime?",
            "the statement that the astronomers considered the work she was hired to do clerical",
            "It shows how her employers ranked the work.",
            [("the statement that brighter stars in the cloud took longer to complete a cycle",
              "This is her finding, not evidence of how she was regarded."),
             ("the statement that every star in the cloud lies at about the same distance from Earth",
              "This explains why the pattern was reliable."),
             ("the statement that Hubble studied a variable star in Andromeda in the 1920s",
              "This shows her method being used, not how she was treated.")],
            "“Clerical” is the passage's plainest sign of how the work was valued."),
    },
    {
        "id": "snow_pump", "title": "The Pump on Broad Street",
        "text": (
            "In the last days of August 1854, cholera broke out in the Soho district of London and killed more "
            "than five hundred people in ten days. Most doctors blamed bad air rising from the sewers. John "
            "Snow, a physician who lived nearby, suspected the water, and he went door to door asking the "
            "families of the dead where they had drawn theirs. Nearly all of them had used the public pump on "
            "Broad Street. The exceptions interested him as much as the rule. A workhouse around the corner, "
            "with more than five hundred inmates and its own well, lost only a handful. The seventy men at the "
            "Broad Street brewery, who drank the beer they made, lost none. Snow took his tallies to the parish "
            "authorities, and on September 8 they removed the pump's handle. The story is usually told as "
            "though that ended the epidemic. Snow knew better. By the time the handle came off, he wrote, most "
            "of the neighborhood had fled and the deaths were already falling. What he had settled was the "
            "cause."),
        "main_idea": q(MAIN,
            "By tracing where victims and non-victims got their water, Snow identified the source of the outbreak, though not, as legend has it, in time to stop it.",
            "The passage credits him with finding the cause and corrects the usual ending.",
            [("By removing the handle of the Broad Street pump, Snow brought the 1854 cholera epidemic to a sudden end.",
              "The passage says the deaths were already falling when the handle came off."),
             ("By studying the sewers of Soho, Snow confirmed what most doctors of his day believed about bad air.",
              "He doubted the bad-air theory and investigated the water instead."),
             ("By interviewing brewery workers, Snow learned that beer could protect people from cholera.",
              "The brewery matters because its men avoided the pump, not because beer is protective.")],
            "The last three sentences separate what Snow achieved from what the legend claims."),
        "inference": q("The passage suggests that the workhouse and the brewery mattered to Snow because they",
            "showed that people close to the pump who did not drink from it were largely spared",
            "Both groups lived or worked nearby and had another source of drink.",
            [("were the first places in Soho where anyone had fallen ill with cholera",
              "The passage says they lost few or none."),
             ("proved that crowded buildings were more dangerous than private houses",
              "A crowded workhouse lost only a handful, which points the other way."),
             ("gave him the authority he needed to have the pump's handle removed",
              "The parish authorities removed it; these places supplied evidence, not authority.")],
            "Exceptions near the pump made the water, not the neighborhood's air, the likely cause."),
        "structure": q(STRUCTURE,
            "It recounts an investigation and its result, then corrects a common belief about what that result achieved.",
            "Investigation first, then “Snow knew better.”",
            [("It presents two rival theories of disease and concludes that neither one was correct.",
              "Snow's theory is treated as right."),
             ("It describes a modern laboratory experiment and then lists its limitations.",
              "The work was door-to-door inquiry in 1854, not a laboratory experiment."),
             ("It argues that city governments respond too slowly to medical emergencies.",
              "The authorities acted on Snow's tallies; no such argument is made.")],
            "The turn comes at “The story is usually told as though that ended the epidemic.”"),
        "wic": q("As used in the passage, the word “drawn” most nearly means",
            "collected", "Families drew water from a pump or well.",
            [("sketched", "No pictures are being made."),
             ("attracted", "The water was fetched, not lured."),
             ("stretched out", "Nothing is being lengthened.")],
            "To draw water is to take it from its source."),
        "evidence": q("Which detail from the passage best supports the claim that removing the pump handle did not end the epidemic?",
            "Snow's remark that most of the neighborhood had fled and the deaths were already falling",
            "It shows the decline began before the handle was removed.",
            [("the fact that nearly all of the families of the dead had used the Broad Street pump",
              "This ties the deaths to the pump; it says nothing about what ended them."),
             ("the fact that the workhouse had its own well and lost only a handful of inmates",
              "This supports the water theory, not the timing of the decline."),
             ("the fact that most doctors blamed bad air rising from the sewers",
              "This reports a rival theory, not the course of the epidemic.")],
            "The timing of the decline is the point at issue."),
    },
    {
        "id": "cabbies", "title": "The Knowledge",
        "text": (
            "To drive one of London's black cabs you must pass an examination known as the Knowledge. "
            "Candidates memorize some 25,000 streets within six miles of Charing Cross, along with thousands of "
            "hotels, theaters, and hospitals, and examiners ask them to recite the shortest route between any "
            "two points. It takes most people three or four years, and many give up. In 2000 the neuroscientist "
            "Eleanor Maguire scanned the brains of sixteen licensed drivers and found that a region involved in "
            "spatial memory, the rear part of the hippocampus, was larger in them than in other men of the same "
            "age. It was largest in those who had driven longest. That finding left open an awkward "
            "possibility: perhaps people born with a large hippocampus are simply the ones who pass. So "
            "Maguire's group later followed trainees from the start. Those who eventually qualified showed "
            "growth in the region. Those who failed, and a comparison group who never trained, did not."),
        "main_idea": q(MAIN,
            "Studies of London cab drivers indicate that mastering the city's streets enlarges a part of the brain used for spatial memory.",
            "Both studies point to learning the streets as the cause of the difference.",
            [("Studies of London cab drivers show that the Knowledge is too difficult and should be shortened.",
              "The passage reports the exam's difficulty without judging it."),
             ("Studies of London cab drivers reveal that people with large brains make the safest drivers.",
              "Safety and overall brain size are never discussed."),
             ("Studies of London cab drivers prove that spatial memory cannot be improved after childhood.",
              "The trainees who qualified showed growth as adults.")],
            "The second study answers the doubt the first one left."),
        "inference": q("The passage implies that the later study of trainees was needed because the 2000 study could not show whether",
            "driving a cab changed the drivers' brains or people with such brains were more likely to become drivers",
            "That is the “awkward possibility” the passage names.",
            [("the drivers who were scanned had truly passed the examination",
              "They are described as licensed; that was not in doubt."),
             ("the hippocampus has anything to do with remembering places",
              "The passage treats its role in spatial memory as established."),
             ("sixteen drivers were enough to represent all the streets of London",
              "The worry concerned cause and effect, not coverage of streets.")],
            "A difference found at one moment cannot show which came first."),
        "structure": q(STRUCTURE,
            "It describes a demanding test, reports a finding about those who passed it, raises a doubt, and tells how the doubt was addressed.",
            "Exam, first study, objection, second study.",
            [("It tells the life story of a single cab driver from training through retirement.",
              "No individual driver is followed."),
             ("It argues that brain scans are unreliable and should not be used in research.",
              "The scans are the passage's evidence, not its target."),
             ("It contrasts London's streets with those of other large cities.",
              "No other city is mentioned.")],
            "The word “So” marks the move from the doubt to the study designed to answer it."),
        "wic": q("As used in the passage, the word “awkward” most nearly means",
            "inconvenient for the conclusion", "The possibility would undercut the finding.",
            [("physically clumsy", "Nothing physical is being described."),
             ("socially embarrassing", "The difficulty is logical, not social."),
             ("hard to pronounce", "Pronunciation is irrelevant here.")],
            "The possibility is awkward because it offers another explanation."),
        "evidence": q("Which finding reported in the passage most directly supports the idea that training itself causes the brain region to grow?",
            "Trainees who qualified showed growth, while those who failed or never trained did not.",
            "It compares the same kind of people with and without the completed training.",
            [("The region was larger in drivers than in other men of the same age.",
              "This is the first finding, which could not rule out a head start."),
             ("Candidates must memorize some 25,000 streets near Charing Cross.",
              "This describes the exam, not a result."),
             ("Most candidates need three or four years, and many give up.",
              "This shows difficulty, not a cause of growth.")],
            "Only the follow-up study tracks change over time."),
    },
    {
        "id": "pharmacy", "title": "Twice a Day",
        "text": (
            "My grandmother did not trust the pharmacist, and the pharmacist, I think, was a little afraid of "
            "my grandmother. I stood between them at the counter every third Thursday. I was eleven. He would "
            "say something like, “Twice a day with food, and she shouldn't take it with the other one, the "
            "white one,” and I would turn and say it in Cantonese, except that I did not know the word for "
            "“dosage” or for half the things that could go wrong with a liver, so what she got was closer to "
            "“Two times. Eat first. Not with the white one.” She would narrow her eyes at how short my "
            "sentence was compared with his. “He said more than that.” “That's all he said.” “Ask him "
            "again.” So I would ask him something else, anything, whether it would rain, and he would answer, "
            "puzzled, and I would turn back and repeat the same three instructions in a different order. This "
            "satisfied her. On the bus home she held the paper bag in her lap with both hands, and I looked out "
            "the window and practiced, under my breath, words I would need next month."),
        "main_idea": q(MAIN,
            "A child interpreting for her grandmother gets by on a small vocabulary and some improvising, and knows it.",
            "The scene shows both the improvising and the narrator's awareness of her limits.",
            [("A child discovers that her grandmother has been given the wrong medicine by a careless pharmacist.",
              "No mistake by the pharmacist occurs."),
             ("A grandmother teaches her granddaughter Cantonese on their bus rides home from the pharmacy.",
              "The narrator practices alone; the grandmother is not teaching."),
             ("A pharmacist loses patience with a customer who refuses to follow his instructions.",
              "He is puzzled, not impatient, and the instructions are passed along.")],
            "The narrator can carry the gist but not the detail, and works around the gap."),
        "inference": q("It can reasonably be inferred that the grandmother asked the narrator to “ask him again” because she",
            "judged from the length of the translation that something had been left out",
            "She narrows her eyes at how short the narrator's sentence is.",
            [("had not been able to hear what the pharmacist said over the noise",
              "No noise is mentioned; her concern is the length of the translation."),
             ("wanted the narrator to practice speaking English with an adult",
              "Nothing suggests the errand is meant as a lesson."),
             ("had already decided not to take the medicine at all",
              "She carries the bag home carefully, which suggests otherwise.")],
            "Her suspicion is tied directly to the mismatch in length."),
        "structure": q(STRUCTURE,
            "It sets up a recurring situation, shows how the narrator handles its difficulty, and closes on a quiet moment afterward.",
            "“Every third Thursday,” the workaround, then the bus ride.",
            [("It describes a single unusual day and explains how it changed the narrator's life.",
              "The events are habitual (“would say,” “would turn”), not a turning point."),
             ("It presents an argument about health care and supports it with a personal example.",
              "No argument is made."),
             ("It alternates between the pharmacist's point of view and the grandmother's.",
              "Everything is told by the narrator.")],
            "The verbs are habitual until the final image on the bus."),
        "wic": q("As used in the passage, the word “satisfied” most nearly means",
            "put her doubts to rest", "After the second round she stops objecting.",
            [("paid what was owed", "No payment is involved."),
             ("ended her hunger", "The sense has nothing to do with eating."),
             ("met a legal requirement", "Nothing legal is at stake.")],
            "She is satisfied in the sense of being convinced."),
        "evidence": q("Which detail from the passage best supports the idea that the narrator felt the limits of her own ability?",
            "On the bus she practiced, under her breath, words she would need next month.",
            "She is preparing for the gaps she knows she has.",
            [("She stood between the two adults at the counter every third Thursday.",
              "This gives the setting, not her view of her skill."),
             ("Her grandmother held the paper bag in her lap with both hands.",
              "This describes the grandmother."),
             ("The pharmacist answered her question about the rain, puzzled.",
              "This shows his reaction to the trick, not her sense of her limits.")],
            "Practicing ahead shows she expects to need words she does not yet have."),
    },
    {
        "id": "inventory", "title": "Inventory",
        "text": (
            "Mr. Okafor handed me a clipboard and pointed at the wall of drawers. “Count what's in each one. "
            "Write the number. Don't round.” There were, I found out later, four hundred and twelve drawers. "
            "The first held hex bolts, quarter-inch, and I counted them twice because I lost my place at sixty. "
            "By the ninth drawer I had a method, tens in a row along the counter's edge, and by the thirtieth I "
            "had stopped feeling sorry for myself and started noticing things. The drawer labeled wing nuts had "
            "a single wing nut in it and about two hundred washers. Somebody had been putting things back "
            "wherever was closest. I wrote “1” on the sheet and then, after a minute, wrote “washers, approx. "
            "200, wrong drawer” in the margin. When Mr. Okafor came by at noon he read the margin for a long "
            "time. I thought I was in trouble. He took the pencil from behind his ear, crossed out “approx.,” "
            "and gave the clipboard back."),
        "main_idea": q(MAIN,
            "A new employee given a tedious counting job begins to pay real attention to it, and his employer holds him to an exact standard.",
            "The narrator's shift in attention and Mr. Okafor's correction are the two events.",
            [("A new employee is scolded by his employer for writing notes on a form that called only for numbers.",
              "Mr. Okafor does not scold him; he corrects one word."),
             ("A new employee finds that the previous worker had been stealing hardware from the drawers.",
              "Parts were misplaced, not stolen."),
             ("A new employee invents a counting method so quick that the job is finished by noon.",
              "At noon he is far from done; there are 412 drawers.")],
            "The passage follows a change in how the narrator does the job and how it is received."),
        "inference": q("Mr. Okafor most likely crossed out “approx.” because he",
            "wanted the washers counted exactly, as he had instructed at the start",
            "His first instruction was “Don't round.”",
            [("thought the narrator had misspelled the abbreviation",
              "Nothing suggests a spelling problem."),
             ("disagreed that the washers were in the wrong drawer",
              "He leaves “wrong drawer” standing."),
             ("wanted the margin of the sheet kept free of notes",
              "He crosses out a single word, not the note.")],
            "The edit repeats his opening rule."),
        "structure": q(STRUCTURE,
            "It begins with an instruction, follows the narrator's changing approach to the task, and ends with a wordless response to his work.",
            "Instruction, method and noticing, then the crossed-out word.",
            [("It opens with the narrator's childhood and moves forward to his first job.",
              "No background before the job is given."),
             ("It compares two hardware stores and the men who own them.",
              "Only one store appears."),
             ("It states a lesson about hard work and then illustrates it with a story.",
              "No lesson is stated anywhere in the passage.")],
            "The passage ends on an action, not a comment."),
        "wic": q("As used in the passage, the word “method” most nearly means",
            "a regular way of doing the task", "He lines the bolts up in tens.",
            [("a scientific theory", "Nothing is being theorized."),
             ("a style of acting", "The theatrical sense does not apply."),
             ("a written set of rules", "His method is a habit of his hands, not a document.")],
            "The method is his system of rows of ten."),
        "evidence": q("Which detail from the passage best supports the idea that the narrator had begun to care about doing the job well?",
            "He added a note about the misplaced washers although he had been asked only for a number.",
            "He goes beyond the instruction because he has noticed a problem.",
            [("He counted the first drawer of bolts twice after losing his place at sixty.",
              "This shows difficulty at the start, not a change in attitude."),
             ("He learned later that the wall held four hundred and twelve drawers.",
              "This is a fact about the task."),
             ("He thought he was in trouble while Mr. Okafor read the margin.",
              "This shows worry, not care for the work.")],
            "The margin note is work nobody asked him for."),
    },
    {
        "id": "tulips", "title": "The Mania That Wasn't",
        "text": (
            "Everyone knows the story of the Dutch tulip mania. In the winter of 1636, the price of rare bulbs "
            "climbed until a single one cost as much as a house on an Amsterdam canal; in February 1637 the "
            "market collapsed, fortunes vanished, and ruined merchants threw themselves into the canals. Almost "
            "all of this comes from one book, published in London in 1841 by a Scottish journalist named "
            "Charles Mackay, who was writing two centuries after the fact and relied heavily on Dutch pamphlets "
            "printed to scold speculators. When the historian Anne Goldgar went through the archives of Dutch "
            "cities for her 2007 study, she found a smaller event. Prices did soar and did crash. But the "
            "buyers were mostly well-off merchants and craftsmen who knew one another, many contracts were "
            "never paid and never enforced, and she could not identify one person driven to bankruptcy by "
            "tulips alone, let alone a suicide. What the crash damaged, Goldgar argues, was trust. People had "
            "given their word and then would not honor it, and in a society that ran on credit that was "
            "alarming enough to be remembered."),
        "main_idea": q(MAIN,
            "Archival research suggests the tulip crash ruined far fewer people than the familiar account claims, and mattered mainly as a breach of trust.",
            "Goldgar's findings shrink the event and relocate its importance.",
            [("Archival research confirms that the tulip crash bankrupted thousands of ordinary Dutch families.",
              "Goldgar could not find one bankruptcy caused by tulips alone."),
             ("Archival research shows that tulip prices never rose as high as people at the time believed.",
              "The passage says prices did soar and did crash."),
             ("Archival research proves that Mackay invented the tulip mania to sell copies of his book.",
              "He is said to have relied on biased pamphlets, not to have invented the event.")],
            "The passage contrasts a dramatic legend with a more modest record."),
        "inference": q("The passage suggests that the pamphlets Mackay relied on are a doubtful source because they",
            "were written to condemn speculation and so had reason to exaggerate its effects",
            "They were “printed to scold speculators.”",
            [("were printed in London and not in the Netherlands",
              "They are described as Dutch pamphlets."),
             ("were written by merchants who had profited from the trade",
              "Their authors' profits are not mentioned; their purpose was to scold."),
             ("had been lost before Mackay began writing his book",
              "He relied on them, so they had not been lost.")],
            "A text meant to scold has a motive to make the damage look worse."),
        "structure": q(STRUCTURE,
            "It retells a well-known story, identifies where the story comes from, and then presents research that revises it.",
            "Legend, its source, then Goldgar's revision.",
            [("It defends a well-known story against a historian who has tried to discredit it.",
              "The passage sides with the revision."),
             ("It explains how to grow rare tulips and why they were once so valuable.",
              "Nothing about cultivation appears."),
             ("It compares the Dutch economy of 1637 with the British economy of 1841.",
              "The year 1841 matters only as the date of Mackay's book.")],
            "The pivot is “Almost all of this comes from one book.”"),
        "wic": q("As used in the passage, the word “honor” most nearly means",
            "keep", "To honor one's word is to do what was promised.",
            [("praise", "No one is being praised."),
             ("decorate", "The ceremonial sense does not fit."),
             ("worship", "Nothing religious is meant.")],
            "They gave their word and would not keep it."),
        "evidence": q("Which detail from the passage best supports Goldgar's view that the crash did little financial damage?",
            "She could not identify one person driven to bankruptcy by tulips alone.",
            "This is direct evidence about financial ruin.",
            [("A single bulb was said to cost as much as a house on an Amsterdam canal.",
              "This belongs to the dramatic story she revises."),
             ("Mackay published his account in London in 1841.",
              "This dates the legend; it is not evidence about losses."),
             ("Dutch society at the time ran on credit.",
              "This explains why broken promises alarmed people.")],
            "The absence of bankruptcies in the archives is her strongest point."),
    },
    {
        "id": "anning", "title": "The Carpenter's Daughter",
        "text": (
            "Mary Anning was twelve when she dug the skeleton of an ichthyosaur out of the cliffs at Lyme "
            "Regis; her brother had spotted the skull the year before. Their father, a carpenter who sold "
            "fossils to tourists on the side, was dead, and the family was living on parish relief. Collecting "
            "was how they ate. Anning went out after winter storms, when landslides exposed fresh rock and also "
            "made the cliffs most likely to come down on her, and over the next three decades she found the "
            "first complete plesiosaur, a pterosaur, and a great many fish. The gentlemen who bought her "
            "specimens wrote the scientific papers. Her name was usually left out. She could not have joined "
            "the Geological Society of London in any case, since it did not admit women until 1919. “The world "
            "has used me so unkindly,” she wrote to a friend, “I fear it has made me suspicious of everyone.” "
            "When she was dying, in 1847, the Society's members took up a collection for her."),
        "main_idea": q(MAIN,
            "Anning made major fossil discoveries out of financial need and received little credit from the scientific men who relied on them.",
            "Need, discoveries, and the missing credit are the passage's three threads.",
            [("Anning gave up fossil collecting after the Geological Society refused to publish her papers.",
              "She collected for three decades, and no refused papers are mentioned."),
             ("Anning became wealthy by selling fossils to the gentlemen of the Geological Society.",
              "The family lived on relief, and a collection was taken up for her at the end."),
             ("Anning and her brother shared equal credit for discovering the first ichthyosaur.",
              "Credit is exactly what the passage says she rarely received.")],
            "The passage sets what she found against how she was treated."),
        "inference": q("The passage implies that Anning collected after winter storms because",
            "new fossils were most likely to be exposed then, despite the added danger",
            "Landslides exposed fresh rock and made the cliffs more dangerous.",
            [("tourists were most likely to be in Lyme Regis during the winter",
              "The timing is tied to landslides, not to visitors."),
             ("the Geological Society paid more for fossils found in winter",
              "No such payment is mentioned."),
             ("the cliffs were safest once the loose rock had already fallen",
              "The passage says the cliffs were then most likely to fall on her.")],
            "The same storms that revealed fossils made the work riskier."),
        "structure": q(STRUCTURE,
            "It recounts a collector's circumstances and finds, then turns to how she was treated by the scientific establishment.",
            "Her life and finds come first; the papers, the Society and the letter follow.",
            [("It explains how ichthyosaurs lived and why they eventually died out.",
              "The animals' biology is not discussed."),
             ("It argues that amateurs make better fossil collectors than trained scientists.",
              "No such comparison is argued."),
             ("It describes the founding of the Geological Society and lists its early members.",
              "The Society appears only in relation to Anning.")],
            "The turn comes with “The gentlemen who bought her specimens wrote the scientific papers.”"),
        "wic": q("As used in the quotation, the word “used” most nearly means",
            "treated", "The world has treated her unkindly.",
            [("consumed", "She is not saying she was used up."),
             ("accustomed", "“Used to” would be a different construction."),
             ("operated", "A person is not being operated like a tool here.")],
            "In older English, to “use” someone unkindly is to treat that person badly."),
        "evidence": q("Which detail from the passage best supports the claim that Anning's contributions went largely unacknowledged?",
            "The men who bought her specimens wrote the papers, and her name was usually left out.",
            "It states directly that her name was omitted.",
            [("Her father had sold fossils to tourists before his death.",
              "This is family background."),
             ("She found the first complete plesiosaur and a pterosaur.",
              "These are her contributions, not evidence that they went unacknowledged."),
             ("She went out collecting after winter storms.",
              "This describes her method.")],
            "Omission from the papers is the passage's direct evidence."),
    },
]
