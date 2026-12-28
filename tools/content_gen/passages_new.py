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
            "statisticians at Columbia University. As the story is usually told, bombers were coming back from missions over Europe with "
            "bullet holes clustered in the wings, the tail, and the middle of the fuselage. Armor is heavy, and "
            "a plane can carry only so much of it. Where should it go? The officers' answer was the obvious one: "
            "put it where the planes were getting hit. Abraham Wald, a mathematician who had left Austria in "
            "1938, disagreed. The holes, he pointed out, had been counted only on aircraft that made it home. A "
            "bomber could evidently take a good many hits to the wings and still fly. What the tallies could not "
            "show were the planes struck in the engines, because those planes were mostly at the bottom of the "
            "Channel or scattered across occupied France. Wald's recommendation was to armor the places where "
            "the returning bombers were clean."),
        "main_idea": q(MAIN,
            "Wald saw that holes on returning bombers marked survivable hits; armor belonged elsewhere.",
            "The passage turns on Wald's point that the counted planes were the survivors.",
            [("Wald persuaded the military that bombers needed far more armor than they had been carrying.",
              "The passage says armor was limited by weight; the question was where to put it, not how much."),
             ("Wald showed that bullet holes in the wings and tail were the main reason bombers were lost.",
              "He argued the reverse: planes hit there were the ones that came back."),
             ("Wald's group at Columbia counted bullet holes more accurately than the officers had done.",
              "The counts are not disputed; what he questioned was which planes had been counted.")],
            "The officers read the holes as weak points; Wald read them as places a plane could be hit and still return."),
        "inference": q("It can reasonably be inferred from the passage that bombers hit in the engines",
            "usually did not return, so their damage went uncounted",
            "The passage says those planes were in the Channel or in France, not back at base.",
            [("were repaired so quickly that their damage was never added to the tallies",
              "Nothing suggests quick repairs; the planes are described as lost."),
             ("were hit far less often than bombers struck in the wings or the tail",
              "The passage gives no reason to think engines were hit less often, only that those planes were not counted."),
             ("already carried more armor around the engines than anywhere else",
              "Wald recommends adding armor there, which implies it was lacking.")],
            "Planes hit in the engines are missing from the data because they are missing altogether."),
        "structure": q(STRUCTURE,
            "It poses a problem, gives the obvious answer, and shows what that answer missed.",
            "Problem, the officers' answer, then Wald's correction.",
            [("It describes a wartime invention and then lists the missions on which it was used.",
              "No invention or list of missions appears."),
             ("It compares two statisticians' careers and explains why one became better known.",
              "Only Wald is discussed, and the subject is one argument, not a career."),
             ("It states a mathematical rule and then works through a numerical example of it.",
              "There is no formula or worked calculation in the passage.")],
            "The passage is built around the reversal of an answer that seemed obvious."),
        "wic": q("As used in the last sentence, the word “clean” most nearly means",
            "undamaged", "The clean places are those without holes.",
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
            "mathematician who wrote a few years later to nominate her for a Nobel Prize had not heard."),
        "main_idea": q(MAIN,
            "Doing work thought clerical, Leavitt found a pattern that lets astronomers measure distances.",
            "The passage pairs her low standing with the reach of what she found.",
            [("Leavitt left the Harvard observatory because women there were not allowed to use the telescopes.",
              "The passage never says she left; she made her discovery there."),
             ("Hubble discovered that brighter variable stars take longer to complete a cycle than fainter ones.",
              "That relationship was Leavitt's finding; Hubble applied it."),
             ("Leavitt proved that the Andromeda galaxy lies far beyond the edge of the Milky Way.",
              "Hubble reached that result, using her method, after her death.")],
            "Her finding turned a star's timing into a measure of its distance."),
        "inference": q("The passage suggests that Leavitt's pattern could be trusted because the stars she compared",
            "were all about equally far away, so apparent brightness could be trusted",
            "The passage says equal distance meant a star that looked brighter was brighter.",
            [("had each been photographed with the same telescope on the very same night",
              "The passage says nothing about when or with what instrument the plates were made."),
             ("were the brightest stars that can be seen anywhere in the southern sky",
              "No claim is made about how they rank against other stars."),
             ("had already had their distances measured by astronomers elsewhere",
              "Had the distances been known, her method would not have been needed.")],
            "Equal distance removes the usual doubt about whether a faint star is dim or merely far."),
        "structure": q(STRUCTURE,
            "It describes a researcher's modest job, her finding, and how late recognition came.",
            "Position, discovery, application, and then the belated letter.",
            [("It lays out a debate between two astronomers and then declares which of them was right.",
              "Leavitt and Hubble are not shown disagreeing."),
             ("It gives step-by-step instructions that a student could follow to measure a star's distance.",
              "The method is summarized in a sentence, not taught as a procedure."),
             ("It traces the history of the Harvard observatory from its founding to the 1920s.",
              "The observatory is only the setting for one person's work.")],
            "The passage frames a major result with the circumstances of the person who produced it."),
        "wic": q("As used in the passage, the word “pulse” most nearly refers to a star's",
            "repeating change in brightness", "Timing the pulse means timing one full cycle.",
            [("sudden and violent final explosion", "These stars vary on a schedule; they do not explode."),
             ("steady motion across the night sky", "The passage concerns changes in brightness, not position."),
             ("average temperature at the surface", "Temperature is never mentioned.")],
            "The pulse is the repeating change she measured."),
        "evidence": q("Which detail from the passage best supports the claim that Leavitt's work was undervalued in her lifetime?",
            "the statement that astronomers considered her assigned work clerical",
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
            "than three hundred people in ten days. Most doctors blamed bad air rising from the sewers. John "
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
            "Snow traced the outbreak to a single water pump, though not, as legend has it, in time to stop it.",
            "The passage credits him with finding the cause and corrects the usual ending.",
            [("By removing the handle of the Broad Street pump, Snow brought the 1854 cholera epidemic to a sudden end.",
              "The passage says the deaths were already falling when the handle came off."),
             ("By studying the sewers of Soho, Snow confirmed what most doctors of his day believed about bad air.",
              "He doubted the bad-air theory and investigated the water instead."),
             ("By interviewing brewery workers, Snow learned that beer could protect people from cholera.",
              "The brewery matters because its men avoided the pump, not because beer is protective.")],
            "The last three sentences separate what Snow achieved from what the legend claims."),
        "inference": q("The passage suggests that the workhouse and the brewery mattered to Snow because they",
            "showed that neighbors who avoided the pump were largely spared",
            "Both groups lived or worked nearby and had another source of drink.",
            [("were the first places in Soho where anyone had fallen ill with cholera",
              "The passage says they lost few or none."),
             ("proved that crowded buildings were more dangerous than private houses",
              "A crowded workhouse lost only a handful, which points the other way."),
             ("gave him the authority he needed to have the pump's handle removed",
              "The parish authorities removed it; these places supplied evidence, not authority.")],
            "Exceptions near the pump made the water, not the neighborhood's air, the likely cause."),
        "structure": q(STRUCTURE,
            "It recounts an investigation, then corrects a common belief about its result.",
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
            "Eleanor Maguire scanned the brains of a group of licensed drivers and found that a region involved in "
            "spatial memory, the rear part of the hippocampus, was larger in them than in other men of the same "
            "age. It was largest in those who had driven longest. That finding left open an awkward "
            "possibility: perhaps people born with a large hippocampus are simply the ones who pass. So "
            "Maguire's group later followed trainees from the start. Those who eventually qualified showed "
            "growth in the region. Those who failed, and a comparison group who never trained, did not."),
        "main_idea": q(MAIN,
            "Studies of London cab drivers indicate that learning the streets enlarges a brain region.",
            "Both studies point to learning the streets as the cause of the difference.",
            [("Studies of London cab drivers show that the Knowledge is too difficult and should be shortened.",
              "The passage reports the exam's difficulty without judging it."),
             ("Studies of London cab drivers reveal that people with large brains make the safest drivers.",
              "Safety and overall brain size are never discussed."),
             ("Studies of London cab drivers prove that spatial memory cannot be improved after childhood.",
              "The trainees who qualified showed growth as adults.")],
            "The second study answers the doubt the first one left."),
        "inference": q("The passage implies that the later study of trainees was needed because the 2000 study could not show whether",
            "the job changed the brain or the brain led to the job",
            "That is the “awkward possibility” the passage names.",
            [("the drivers who were scanned had truly passed the examination",
              "They are described as licensed; that was not in doubt."),
             ("the hippocampus has anything at all to do with remembering places",
              "The passage treats its role in spatial memory as established."),
             ("the drivers scanned were enough to represent all the streets of London",
              "The worry concerned cause and effect, not coverage of streets.")],
            "A difference found at one moment cannot show which came first."),
        "structure": q(STRUCTURE,
            "It reports a finding about people who passed a test and tells how a doubt was checked.",
            "Exam, first study, objection, second study.",
            [("It tells the life story of a single cab driver, from his training through his retirement.",
              "No individual driver is followed."),
             ("It argues that brain scans are unreliable and should not be used in research on memory.",
              "The scans are the passage's evidence, not its target."),
             ("It contrasts the layout of London's streets with the layouts of other large cities.",
              "No other city is mentioned.")],
            "The word “So” marks the move from the doubt to the study designed to answer it."),
        "wic": q("As used in the passage, the word “awkward” most nearly means",
            "inconvenient", "The possibility would undercut the finding.",
            [("clumsy in movement", "A new skater is awkward in that sense; a possibility cannot stumble."),
             ("socially embarrassing", "A silence at dinner is awkward in that sense; this doubt troubles "
                                       "an argument, not a guest."),
             ("difficult to pronounce", "A name can be awkward to say, but it is the idea that causes "
                                        "trouble here.")],
            "The possibility is awkward because it offers another explanation."),
        "evidence": q("Which finding reported in the passage most directly supports the idea that training itself causes the brain region to grow?",
            "Trainees who qualified showed growth; those who failed did not.",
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
            "A child interpreting for a grandmother gets by on few words and some improvising.",
            "The scene shows both the improvising and the narrator's awareness of its limits.",
            [("A child discovers that a grandmother has been given the wrong medicine by a careless pharmacist.",
              "No mistake by the pharmacist occurs."),
             ("A grandmother teaches her grandchild Cantonese on their bus rides home from the pharmacy.",
              "The narrator practices alone; the grandmother is not teaching."),
             ("A pharmacist loses patience with a customer who refuses to follow his instructions.",
              "He is puzzled, not impatient, and the instructions are passed along.")],
            "The narrator can carry the gist but not the detail, and works around the gap."),
        "inference": q("It can reasonably be inferred that the grandmother asked the narrator to “ask him again” because she",
            "judged from its length that the translation left something out",
            "She narrows her eyes at how short the narrator's sentence is.",
            [("had not been able to hear what the pharmacist said over the noise",
              "No noise is mentioned; her concern is the length of the translation."),
             ("wanted the narrator to practice speaking English with an adult",
              "Nothing suggests the errand is meant as a lesson."),
             ("had already decided not to take the medicine at all",
              "She carries the bag home carefully, which suggests otherwise.")],
            "Her suspicion is tied directly to the mismatch in length."),
        "structure": q(STRUCTURE,
            "It sets up a recurring errand, shows how the narrator copes, and closes on the ride home.",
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
        "evidence": q("Which detail from the passage best supports the idea that the narrator felt the limits of his or her own ability?",
            "On the bus the narrator practiced words that would be needed next month.",
            "The narrator is preparing for gaps already noticed.",
            [("The narrator stood between the two adults at the counter every third Thursday.",
              "This gives the setting, not the narrator's view of the skill."),
             ("Her grandmother held the paper bag in her lap with both hands.",
              "This describes the grandmother."),
             ("The pharmacist answered the question about the rain, puzzled.",
              "This shows his reaction to the trick, not the narrator's sense of limits.")],
            "Practicing ahead shows the narrator expects to need words not yet learned."),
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
            "A new employee warms to a dull counting job, and the employer insists on exactness.",
            "The narrator's shift in attention and Mr. Okafor's correction are the two events.",
            [("A new employee is scolded by the employer for writing notes on a form that called only for numbers.",
              "Mr. Okafor does not scold; he corrects one word."),
             ("A new employee finds that the previous worker had been stealing hardware from the drawers.",
              "Parts were misplaced, not stolen."),
             ("A new employee invents a counting method so quick that the job is finished by noon.",
              "At noon the job is far from done; there are 412 drawers.")],
            "The passage follows a change in how the narrator does the job and how it is received."),
        "inference": q("Mr. Okafor most likely crossed out “approx.” because he",
            "wanted the washers counted exactly, as instructed",
            "His first instruction was “Don't round.”",
            [("thought the narrator had misspelled the abbreviation",
              "Nothing suggests a spelling problem."),
             ("disagreed that the washers were in the wrong drawer",
              "He leaves “wrong drawer” standing."),
             ("wanted the margin of the sheet kept free of notes",
              "He crosses out a single word, not the note.")],
            "The edit repeats his opening rule."),
        "structure": q(STRUCTURE,
            "It opens with an instruction, follows the task, and ends on a silent reply.",
            "Instruction, method and noticing, then the crossed-out word.",
            [("It opens with the narrator's childhood and then moves forward to a first job.",
              "No background before the job is given."),
             ("It compares two hardware stores and the very different men who own them.",
              "Only one store appears."),
             ("It states a lesson about hard work and then illustrates it with a short story.",
              "No lesson is stated anywhere in the passage.")],
            "The passage ends on an action, not a comment."),
        "wic": q("As used in the passage, the word “method” most nearly means",
            "a set way of working", "The bolts are lined up in tens.",
            [("a scientific theory", "Nothing is being theorized."),
             ("a style of acting", "The theatrical sense does not apply."),
             ("a written set of rules", "The method is a habit of the hands, not a document.")],
            "The method is the system of rows of ten."),
        "evidence": q("Which detail from the passage best supports the idea that the narrator had begun to care about doing the job well?",
            "The narrator added a note about misplaced washers though asked only for a number.",
            "The note goes beyond the instruction because a problem has been noticed.",
            [("The narrator counted the first drawer of bolts twice after losing count at sixty.",
              "This shows difficulty at the start, not a change in attitude."),
             ("The narrator learned later that the wall held four hundred and twelve drawers.",
              "This is a fact about the task."),
             ("The narrator expected trouble while Mr. Okafor read the margin.",
              "This shows worry, not care for the work.")],
            "The margin note is work nobody asked for."),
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
            "Archival research suggests the tulip crash ruined few people and mainly damaged trust.",
            "Goldgar's findings shrink the event and relocate its importance.",
            [("Archival research confirms that the tulip crash bankrupted thousands of ordinary Dutch families.",
              "Goldgar could not find one bankruptcy caused by tulips alone."),
             ("Archival research shows that tulip prices never rose as high as people at the time believed.",
              "The passage says prices did soar and did crash."),
             ("Archival research proves that Mackay invented the tulip mania to sell copies of his book.",
              "He is said to have relied on biased pamphlets, not to have invented the event.")],
            "The passage contrasts a dramatic legend with a more modest record."),
        "inference": q("The passage suggests that the pamphlets Mackay relied on are a doubtful source because they",
            "were meant to condemn speculators and so might exaggerate",
            "They were “printed to scold speculators.”",
            [("were printed in London and not in the Netherlands",
              "They are described as Dutch pamphlets."),
             ("were written by merchants who had profited from the trade",
              "Their authors' profits are not mentioned; their purpose was to scold."),
             ("had been lost before Mackay began writing his book",
              "He relied on them, so they had not been lost.")],
            "A text meant to scold has a motive to make the damage look worse."),
        "structure": q(STRUCTURE,
            "It retells a familiar story, traces its source, and presents research revising it.",
            "Legend, its source, then Goldgar's revision.",
            [("It defends a well-known story against a historian who has tried to discredit it.",
              "The passage sides with the revision."),
             ("It explains how rare tulips are grown and why collectors once paid so much for them.",
              "Nothing about cultivation appears."),
             ("It compares the Dutch economy of 1637 with the British economy of 1841 in detail.",
              "The year 1841 matters only as the date of Mackay's book.")],
            "The pivot is “Almost all of this comes from one book.”"),
        "wic": q("As used in the passage, the word “honor” most nearly means",
            "keep", "To honor one's word is to do what was promised.",
            [("praise", "A city honors a hero in that sense; these people did not keep their word."),
             ("decorate", "A soldier is honored with a medal in that sense; a word is honored by being kept."),
             ("worship", "People honor a god in that sense; a word is honored by being kept.")],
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
            "specimens wrote the scientific papers. Her name was often left out. She could not have joined "
            "the Geological Society of London in any case, since no woman could be a full member until 1919. “The world "
            "has used me so unkindly,” she wrote in a letter, “I fear it has made me suspicious of everyone.” "
            "In 1846, hearing that she had cancer, its members raised money to help."),
        "main_idea": q(MAIN,
            "Anning made major fossil finds out of need and got little credit for them.",
            "Need, discoveries, and the missing credit are the passage's three threads.",
            [("Anning gave up fossil collecting after the Geological Society refused to publish her papers.",
              "She collected for three decades, and no refused papers are mentioned."),
             ("Anning became wealthy by selling fossils to the gentlemen of the Geological Society.",
              "The family lived on relief, and money had to be raised for her at the end."),
             ("Anning and her brother shared equal credit for discovering the first ichthyosaur.",
              "Credit is exactly what the passage says she rarely received.")],
            "The passage sets what she found against how she was treated."),
        "inference": q("The passage implies that Anning collected after winter storms because those",
            "storms exposed new fossils, despite the added danger",
            "Landslides exposed fresh rock and made the cliffs more dangerous.",
            [("winters brought the most tourists to Lyme Regis",
              "The timing is tied to landslides, not to visitors."),
             ("months were when the Geological Society paid the most for fossils",
              "No such payment is mentioned."),
             ("storms left the cliffs safer once the loose rock had fallen",
              "The passage says the cliffs were then most likely to fall on her.")],
            "The same storms that revealed fossils made the work riskier."),
        "structure": q(STRUCTURE,
            "It recounts a collector's life and finds, then how scientists treated her.",
            "Her life and finds come first; the papers, the Society and the letter follow.",
            [("It explains how ichthyosaurs lived in ancient seas and why they eventually died out.",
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
            "The men who bought her specimens wrote the papers and often left her name out.",
            "It states directly that her name was omitted.",
            [("Her father had sold fossils to tourists on the side before his death.",
              "This is family background."),
             ("She found the first complete plesiosaur, a pterosaur, and many fish.",
              "These are her contributions, not evidence that they went unacknowledged."),
             ("She went out collecting after winter storms, when landslides exposed rock.",
              "This describes her method.")],
            "Omission from the papers is the passage's direct evidence."),
    },
]

PASSAGES4 += [
    {
        "id": "wegener", "title": "A Meteorologist's Geology",
        "text": (
            "Alfred Wegener was trained in astronomy and made his living as a meteorologist, which did not "
            "help his case when, in 1912, he told geologists that the continents move. His evidence was "
            "not trivial. The coast of Brazil fits against the coast of West Africa. Fossils of "
            "Mesosaurus, a small reptile of shallow coastal waters that could not have swum an ocean, turn "
            "up on both sides of the South Atlantic and nowhere else. Wegener proposed that all the land "
            "had once been joined in a single mass and had since drifted apart. What he could not supply "
            "was a force. He suggested that the continents plow through the ocean floor, pushed by forces "
            "arising from the Earth's rotation, and physicists showed without much trouble that those "
            "pushes were far too weak. Most geologists, especially American ones, dismissed the whole idea "
            "along with its mechanism. Wegener died on the Greenland ice in 1930. Thirty years later, "
            "surveys of the sea floor showed new crust forming along mid-ocean ridges and spreading "
            "outward, and the continents were found to be riding on it."),
        "main_idea": q(MAIN,
            "Wegener had good evidence that continents move but no workable cause, so his idea was long rejected.",
            "Evidence, missing mechanism, rejection, later vindication.",
            [("Wegener's claim that continents move was rejected because the fossil evidence he offered turned out to be mistaken.",
              "The passage calls his evidence “not trivial”; the weak point was the mechanism."),
             ("Wegener proved in 1912 that the continents ride on crust spreading outward from ridges in the ocean floor.",
              "That was found thirty years after his death."),
             ("Wegener abandoned geology for meteorology after physicists showed that his calculations were wrong.",
              "He was a meteorologist from the start and is not said to have given up the idea.")],
            "The passage separates the observation, which held up, from the explanation, which did not."),
        "inference": q("The passage suggests that Mesosaurus fossils supported Wegener's idea because the animal",
            "could not have crossed an ocean, so the lands where it lived were probably once joined",
            "A slow swimmer that lived near the shore and is found on both sides of an ocean needs an "
            "explanation other than swimming.",
            [("is found on every continent, which shows that all land was once covered by a shallow sea",
              "The fossils turn up on both sides of the South Atlantic “and nowhere else.”"),
             ("was a strong ocean swimmer that could spread quickly from one coast to another",
              "The passage says it could not have swum an ocean."),
             ("lived so recently that the continents cannot have moved very far since its time",
              "Nothing is said about when it lived relative to the drift.")],
            "If the animal could not cross the water, the water must once have been absent."),
        "structure": q(STRUCTURE,
            "It presents a proposal, why it failed to persuade, and its later confirmation.",
            "Proposal and evidence, the missing force, then the sea-floor surveys.",
            [("It presents two competing proposals and explains why scientists now reject both of them.",
              "Only one proposal is discussed, and it is ultimately supported."),
             ("It describes an expedition to Greenland and the scientific results that came from it.",
              "Greenland is mentioned only as the place Wegener died."),
             ("It lists the steps by which new crust forms and spreads along the mid-ocean ridges.",
              "Sea-floor spreading appears in one closing sentence, not as a list of steps.")],
            "The passage follows the idea from its proposal through its rejection to its acceptance."),
        "wic": q("As used in the passage, the word “supply” most nearly means",
            "provide", "He could not provide a force that would move continents.",
            [("store", "A supply is something kept in store, but the word is a verb here: he had no force "
                       "to offer."),
             ("deliver goods to", "A company supplies a shop in that sense; what Wegener lacked was a "
                                  "cause, not goods."),
             ("replace", "He is not substituting one thing for another.")],
            "What he lacked was a cause to offer."),
        "evidence": q("Which detail from the passage best supports the claim that Wegener's idea was rejected for its mechanism and not for lack of evidence?",
            "Physicists showed the pushes he proposed were far too weak.",
            "This is the specific failure the passage identifies.",
            [("The coast of Brazil fits against the coast of West Africa.",
              "This is part of the evidence in his favor."),
             ("Wegener was trained in astronomy and worked as a meteorologist.",
              "His background did not help, but it is not the reason given for the rejection."),
             ("Surveys later showed new crust forming along mid-ocean ridges.",
              "This explains the later acceptance, not the earlier rejection.")],
            "The passage says what he “could not supply was a force.”"),
    },
    {
        "id": "betty_crow", "title": "Betty's Hook",
        "text": (
            "In 2002, researchers at Oxford gave two New Caledonian crows a problem: a small bucket of "
            "meat at the bottom of a clear tube, and a choice between a straight wire and a hooked one. "
            "The male flew off with the hook. The female, Betty, was left with the straight wire. She "
            "poked at the bucket for a while, then wedged one end of the wire against the base of the "
            "tube, pulled it into a bend with her beak, and lifted the bucket out. She did it again on "
            "nine of the next ten trials. The report became famous, because Betty had apparently never "
            "handled wire, and bending a tool to fit a task she had just met looked a great deal like "
            "insight. Years later, a team that had caught wild New Caledonian crows for a study saw them "
            "bend the sticks they use for digging out grubs, in much the same way and without any "
            "prompting. That does not make Betty less clever. It does suggest she may have been adapting a "
            "habit of her species rather than inventing something on the spot."),
        "main_idea": q(MAIN,
            "A crow's famous feat of bending wire into a hook may reflect a species habit, not sudden insight.",
            "The later field observations change how the experiment is read.",
            [("A crow's famous feat of bending wire into a hook was later shown to have been staged by the researchers.",
              "Nothing suggests the experiment was staged."),
             ("A crow's famous feat of bending wire into a hook proved that crows are more intelligent than apes.",
              "No comparison with apes is made."),
             ("A crow's famous feat of bending wire into a hook could not be repeated in any later trial.",
              "She repeated it on nine of the next ten trials.")],
            "The passage keeps the feat and revises its interpretation."),
        "inference": q("The passage suggests that the original report drew so much attention mainly because Betty",
            "seemed to solve a new problem with a material she had no experience of",
            "She “had apparently never handled wire.”",
            [("was the first crow that scientists had ever managed to keep in a laboratory",
              "Nothing of the kind is claimed."),
             ("had been carefully trained by the researchers to bend wire into hooks",
              "Training would have made the result unremarkable; the passage implies none."),
             ("chose the straight wire even though the hooked one was still available",
              "The male had taken the hook; she was left with the straight wire.")],
            "Novelty is what made the act look like insight."),
        "structure": q(STRUCTURE,
            "It describes an experiment and its fame, then a later observation that qualifies it.",
            "Experiment, fame, and the finding “years later.”",
            [("It describes an experiment, explains why its results were faked, and calls for stricter rules.",
              "No fakery or call for rules appears."),
             ("It compares the intelligence of two crows and concludes that the male was the cleverer.",
              "The male simply flies off with the hook."),
             ("It summarizes several experiments that all reached the same conclusion about crows.",
              "The second study complicates the first; they do not simply agree.")],
            "The last three sentences reinterpret what came before."),
        "wic": q("As used in the passage, the word “met” most nearly means",
            "encountered", "She had only just come across the task.",
            [("satisfied", "A plan meets a need in that sense, but the task was new to her; she had not "
                           "yet dealt with it."),
             ("been introduced to socially", "People meet at a party in that sense; the crow had come "
                                             "across a problem."),
             ("gathered with others", "A club meets on Fridays in that sense; nobody gathers here.")],
            "A task “she had just met” is one she had just encountered."),
        "evidence": q("Which detail from the passage best supports the idea that Betty's behavior was not entirely an invention of the moment?",
            "Crows caught in the wild were later seen bending sticks the same way.",
            "It shows the behavior exists in the species without prompting.",
            [("Betty succeeded again on nine of the next ten trials.",
              "This shows reliability, not where the behavior came from."),
             ("The male crow flew off with the hooked wire.",
              "This explains why she had only the straight wire."),
             ("The bucket of meat sat at the bottom of a clear tube.",
              "This describes the apparatus.")],
            "The field observation is what suggests a species-wide habit."),
    },
    {
        "id": "nightingale", "title": "The Diagram",
        "text": (
            "Florence Nightingale came back from the Crimean War with a reputation as a nurse and a "
            "trunk full of numbers. During her first winter at the army hospital in Scutari, more than four "
            "thousand soldiers had died there, and when she worked through the records, it turned out that wounds accounted for a small share of them. Typhus, cholera, and "
            "dysentery had killed most. The deaths fell sharply after a sanitary commission cleaned out the "
            "sewers and improved the ventilation in the spring of 1855. Nightingale wanted the army's medical "
            "system reformed, and she doubted that the officials who could reform it would read a table. So she "
            "drew the figures instead: a circle cut into twelve wedges, one for each month, each wedge's area "
            "showing how many had died, with the deaths from preventable disease in blue swamping the red of "
            "battle. She had it printed and sent it to members of Parliament and to the Queen. In 1858 she "
            "became the first woman elected to the Statistical Society of London."),
        "main_idea": q(MAIN,
            "Nightingale used a striking diagram of army deaths to press for sanitary reform.",
            "The numbers, the diagram, and its intended audience are the heart of the passage.",
            [("Nightingale discovered the bacteria responsible for typhus and cholera in army hospitals.",
              "The passage says nothing about identifying germs."),
             ("Nightingale's diagram showed that most soldiers at Scutari died of battle wounds.",
              "It showed the opposite: disease far outweighed wounds."),
             ("Nightingale left nursing for statistics because the army refused to adopt her reforms.",
              "No such refusal or change of career is described.")],
            "The passage is about turning mortality records into an argument people would look at."),
        "inference": q("It can reasonably be inferred that Nightingale chose a diagram over a table because she believed",
            "officials would take in a picture more readily than figures",
            "She doubted they “would read a table.”",
            [("a diagram could be printed far more cheaply than a table",
              "Cost is never mentioned."),
             ("the figures were too uncertain to be set out exactly",
              "The records were worked through; uncertainty is not the issue."),
             ("a statistician had advised her that tables were inaccurate",
              "No such advice is reported.")],
            "Her choice follows from her doubt about her readers."),
        "structure": q(STRUCTURE,
            "It reports what the records showed and how the finding was put to those in power.",
            "Findings first, then the diagram and its recipients.",
            [("It describes a battle in the Crimean War and then counts the soldiers wounded in it.",
              "No battle is described."),
             ("It explains how to draw a wedge diagram and then gives several unrelated examples.",
              "Only one diagram is described, and only briefly."),
             ("It criticizes Parliament for ignoring a report and then proposes new laws.",
              "Parliament's response is not discussed.")],
            "The word “So” links the finding to the form she gave it."),
        "wic": q("As used in the passage, the word “swamping” most nearly means",
            "greatly exceeding", "The blue area dwarfs the red.",
            [("flooding with water", "The literal sense does not apply to areas on a chart."),
             ("mixing with", "The two colors are contrasted, not blended."),
             ("hiding behind", "The blue overwhelms the red; it is not concealed by it.")],
            "The blue wedges are far larger than the red."),
        "evidence": q("Which detail from the passage best supports the claim that most of the deaths at Scutari could have been prevented?",
            "Deaths fell sharply after the sewers were cleaned out.",
            "A drop after sanitary work shows the deaths were avoidable.",
            [("More than four thousand soldiers died during her first winter.",
              "This gives the scale, not whether the deaths were preventable."),
             ("She sent the diagram to members of Parliament and to the Queen.",
              "This concerns the audience."),
             ("The circle was cut into twelve wedges, one for each month.",
              "This describes the diagram's design.")],
            "The fall in deaths after the cleanup is the evidence of preventability."),
    },
    {
        "id": "maier", "title": "Storage Locker",
        "text": (
            "In 2007 a young man named John Maloof, looking for old pictures of his Chicago neighborhood, bought at an auction a box of negatives from a storage locker whose rent had gone unpaid. "
            "He did not find what he wanted. What he found, once he began scanning the film, were street photographs: old people in a Polish neighborhood, women dressed too grandly for the afternoon, the photographer's own shadow. They were good, and there were tens of thousands "
            "of them. The photographer was Vivian Maier, who had worked for forty years as a nanny for families "
            "in the Chicago suburbs and had shown her pictures to almost no one. Much of her film she never "
            "even developed. Maloof searched for her name online and found nothing until April 2009, when an "
            "obituary turned up. She had died a few days earlier. Her work has since hung in museums on several "
            "continents, which raises a question nobody can answer. Maier went to great trouble to take these "
            "pictures and equal trouble, it seems, to keep them to herself."),
        "main_idea": q(MAIN,
            "A trove of fine photographs by a woman who never showed them was found by chance.",
            "The chance purchase, the quality of the work, and her privacy are the passage's points.",
            [("A collector spent years tracking down a famous photographer whose work had been stolen.",
              "Maier was unknown, and nothing was stolen."),
             ("A nanny gave up photography when museums in Chicago declined to exhibit her work.",
              "She showed her pictures to almost no one; no museum turned her down."),
             ("A buyer at an auction found the neighborhood pictures he had been searching for.",
              "He “did not find what he wanted.”")],
            "The passage is about work discovered by accident and a maker who kept it private."),
        "inference": q("The passage suggests that Maier and Maloof never met because",
            "he found no trace of her until just after she had died",
            "His search turned up nothing until her obituary.",
            [("she had moved away from Chicago many years before",
              "The passage does not say she left."),
             ("she refused his repeated requests to see her",
              "He could not locate her, so there were no requests."),
             ("he did not think the photographs were worth pursuing",
              "He scanned them and judged them good.")],
            "The obituary appeared days after her death."),
        "structure": q(STRUCTURE,
            "It recounts a chance discovery and its maker, and ends on an open question.",
            "Purchase, identification, and the question “nobody can answer.”",
            [("It recounts a photographer's training and then analyzes her three best-known pictures.",
              "Her training is not mentioned."),
             ("It argues that auction houses should return personal property to its owners.",
              "No argument about auctions is made."),
             ("It compares street photography in Chicago with street photography elsewhere.",
              "No such comparison appears.")],
            "The passage closes on a puzzle, not a conclusion."),
        "wic": q("As used in the passage, the word “developed” most nearly means",
            "made into images", "Undeveloped film has not been turned into pictures.",
            [("built up over time", "The general sense of growth does not apply to film."),
             ("explained in detail", "Nothing is being explained."),
             ("improved in skill", "The word describes film, not her ability.")],
            "To develop film is to process it so the image appears."),
        "evidence": q("Which detail from the passage best supports the idea that Maier did not seek an audience?",
            "She had shown her pictures to almost no one.",
            "It states directly that she kept the work private.",
            [("She worked for forty years as a nanny.",
              "Her job does not show whether she sought viewers."),
             ("The box of negatives was bought at an auction.",
              "The sale is unrelated to her wishes."),
             ("Her work has hung in museums on several continents.",
              "This happened after her death and was not her doing.")],
            "The statement about showing her work is the direct evidence."),
    },
    {
        "id": "gertie", "title": "Galloping Gertie",
        "text": (
            "The Tacoma Narrows Bridge opened on July 1, 1940, and was already famous for misbehaving. Its deck "
            "was unusually slender, stiffened by steel plate girders only eight feet deep, and in even a "
            "moderate wind it rose and fell in long waves. Workers had named it Galloping Gertie. Drivers "
            "crossed for the fun of watching the car ahead sink out of sight. On the morning of November 7, in "
            "a steady wind of about forty miles an hour, the motion changed. Instead of rolling, the deck began "
            "to twist, one edge rising as the other dropped, and at about eleven o'clock the center span tore loose and fell into Puget Sound. For decades physics textbooks used the film of the "
            "collapse to illustrate resonance, as if the wind had pushed the bridge in time with its natural "
            "swing the way a child pumps a swing. Engineers who have studied the failure describe something "
            "different. The gusts were not rhythmic. The twisting deck itself changed the way air flowed around "
            "it, and each twist drew more energy from the steady wind for the next one."),
        "main_idea": q(MAIN,
            "The bridge's collapse, long taught as resonance, is better explained by twisting fed by wind.",
            "The passage corrects the textbook account.",
            [("The bridge's collapse, long blamed on its design, was actually caused by an unusually violent storm.",
              "The wind was steady and about forty miles an hour, not a violent storm."),
             ("The bridge's collapse showed that slender bridges are always safer than heavily stiffened ones.",
              "The slender deck is presented as the source of trouble."),
             ("The bridge's collapse could have been prevented if drivers had been kept off the deck.",
              "Traffic is not given as a cause.")],
            "The final sentences replace one explanation with another."),
        "inference": q("The passage suggests that the textbook explanation is mistaken because resonance would require",
            "pushes in a regular rhythm, which this wind lacked",
            "The passage says the gusts were not rhythmic.",
            [("a wind much stronger than forty miles an hour",
              "Strength is not the objection; timing is."),
             ("a deck far heavier than the one that was built",
              "Weight is not discussed as a condition for resonance."),
             ("many more cars on the bridge than were present",
              "Cars play no part in either explanation.")],
            "A swing is pumped in time; a steady wind has no beat."),
        "structure": q(STRUCTURE,
            "It describes a structure's failure, then replaces the standard explanation with another.",
            "Behavior, collapse, textbook account, engineers' account.",
            [("It describes a structure's design and then argues that it should be rebuilt as it was.",
              "No rebuilding is proposed."),
             ("It tells the story of a bridge from the viewpoint of one of the workers who built it.",
              "No worker's viewpoint is adopted."),
             ("It defines resonance and then gives three everyday examples of it.",
              "Resonance is mentioned in order to be set aside.")],
            "The turn comes at “Engineers who have studied the failure describe something different.”"),
        "wic": q("As used in the first sentence, the word “misbehaving” most nearly means",
            "moving in unwanted ways", "The deck rose and fell in waves.",
            [("breaking the law", "A bridge cannot break a law; the word jokes about the way the deck moved."),
             ("being rude to visitors", "A child misbehaves in that sense, and the word is borrowed from "
                                        "there as a joke about the deck."),
             ("costing more than planned", "Nothing is said about money; the next sentence describes the "
                                           "moving deck.")],
            "The word is applied playfully to the deck's unwanted motion."),
        "evidence": q("Which detail from the passage best supports the claim that the bridge showed signs of trouble before the day it fell?",
            "The deck rose and fell in waves in even a moderate wind.",
            "This describes its behavior from the time it opened.",
            [("The center span fell into Puget Sound.",
              "This is the collapse itself."),
             ("The wind on November 7 blew at about forty miles an hour.",
              "This describes the final day."),
             ("Textbooks used the film to illustrate resonance.",
              "This concerns how the event was later explained.")],
            "The earlier waves are the warning sign."),
    },
    {
        "id": "garnet_street", "title": "The Hill on Garnet Street",
        "text": (
            "My uncle Dale taught me to drive in a truck older than I was, and he taught me the way he did "
            "everything, by assuming I already knew. “Clutch in. First. Ease off. Gas.” The truck lurched and "
            "died. He looked out his window at a field as if the field had done it. We did this eleven times in "
            "the church parking lot, and on the twelfth the truck rolled forward like it had only been waiting "
            "for me to ask properly, and I got so excited I forgot there was a second gear. He let me find it. "
            "Then he directed me, without explanation, to the stop sign at the top of Garnet Street, which is "
            "the steepest hill in town, and a car pulled up close behind us. I understood then what the parking "
            "lot had been for. “I can't,” I said. Dale turned the radio on. It was a farm report, hog prices. "
            "I let the clutch out too fast, and the truck stalled and rolled back a foot before I caught the "
            "brake, and the driver behind us did not honk, which I have always thought was kind."),
        "main_idea": q(MAIN,
            "The narrator recalls learning to drive from an uncle who said little and did not step in.",
            "Dale's silence and the narrator's struggle run through the whole scene.",
            [("The narrator recalls an accident on a steep hill that ended the driving lessons for good.",
              "The truck rolls back a foot; there is no accident."),
             ("The narrator recalls an uncle whose detailed explanations made driving seem easy.",
              "Dale gives almost no explanation."),
             ("The narrator recalls deciding never to drive again after a stranger's rudeness.",
              "The stranger is remembered as kind.")],
            "The passage is a memory of being taught by being left to it."),
        "inference": q("When the narrator says, “I understood then what the parking lot had been for,” the narrator most likely means that",
            "the earlier practice was preparation for a hill start",
            "The hill demands the same skill under harder conditions.",
            [("the church allowed only family members to use its lot",
              "Nothing is said about who may use the lot."),
             ("Dale had hoped to avoid being seen by the neighbors",
              "No concern about being seen is mentioned."),
             ("the truck could not be driven on public streets",
              "They drive it to Garnet Street.")],
            "Starting from a stop is what the lot taught and what the hill tests."),
        "structure": q(STRUCTURE,
            "It moves from practice in a safe place to a harder test and stops mid-test.",
            "Parking lot, then the hill, ending with the stall.",
            [("It moves from a description of a truck to an explanation of how its gears work.",
              "The mechanics are never explained."),
             ("It moves from an argument between two relatives to their reconciliation.",
              "They do not argue."),
             ("It moves from the present day back to the narrator's earliest memory.",
              "The whole passage is one remembered afternoon.")],
            "The passage ends before we learn whether the narrator gets up the hill."),
        "wic": q("As used in the passage, the word “died” most nearly means",
            "stopped running", "The engine stalls.",
            [("broke down for good", "The truck starts again at once; they try eleven times that day."),
             ("faded from memory", "The truck is not being forgotten."),
             ("was sold", "The truck is still being driven.")],
            "An engine that “dies” has stalled."),
        "evidence": q("Which detail from the passage best supports the idea that Dale's way of teaching was to say as little as possible?",
            "Dale answered “I can't” by turning the radio on.",
            "He answers a plea with no words at all.",
            [("The truck was older than the narrator who drove it.",
              "The truck's age says nothing about how Dale taught."),
             ("Garnet Street is the steepest hill in the whole town.",
              "This describes the test, not his manner."),
             ("The driver behind them did not honk.",
              "This concerns the stranger.")],
            "Turning on the radio is his whole reply."),
    },
    {
        "id": "later_bell", "title": "Fifty-Five Minutes",
        "text": (
            "When Seattle's school district moved the start of the high school day from 7:50 to 8:45 in the "
            "fall of 2016, the objections were the ones you would expect. Buses would have to be rescheduled. "
            "Practices would run into the dark. And teenagers, everyone said, would just stay up later. "
            "Researchers at the University of Washington decided to check that last one. They had students at "
            "two schools wear wrist monitors for two weeks, the spring before the change and again the spring "
            "after. The students did not go to bed appreciably later. They slept, on average, thirty-four "
            "minutes more a night, and their grades in the class where the study was run went up by a few "
            "points. I do not think this settles the bus problem, which is real, and I notice that the study "
            "measured two schools and one class. But the claim I heard most often at the board meeting in my "
            "own town last month, that a later bell only hands kids another hour on their phones, was tested "
            "once, carefully, and turned out to be wrong. It would be nice if the people repeating it had to "
            "say why they still believe it."),
        "main_idea": q(MAIN,
            "A careful study undercuts one objection to later start times and leaves others standing.",
            "The writer uses the study against one claim and concedes the rest.",
            [("A careful study proves that later school start times solve every problem that schools face.",
              "The writer says the bus problem is real and the study was small."),
             ("A careful study shows that teenagers who start school later simply stay up later at night.",
              "The study found they did not go to bed appreciably later."),
             ("A careful study demonstrates that wrist monitors are an unreliable way to measure sleep.",
              "The monitors are the study's method, not its target.")],
            "The argument is narrow: one objection was tested and failed."),
        "inference": q("The writer mentions that the study “measured two schools and one class” most likely in order to",
            "acknowledge the limits of the evidence being relied on",
            "It appears alongside the concession about buses.",
            [("suggest that the researchers were careless in their work",
              "The writer calls the test careful."),
             ("show that most Seattle schools refused to take part",
              "No refusals are mentioned."),
             ("argue that the study should not have been published",
              "The writer relies on the study.")],
            "It is a concession, offered before the main point."),
        "structure": q(STRUCTURE,
            "It lists objections, tests one, concedes limits, and presses its point.",
            "Objections, study, concession (“I do not think this settles...”), then “But.”",
            [("It lists the benefits of a policy and then explains how each one was achieved.",
              "It begins with objections, not benefits."),
             ("It tells the history of a school district and then predicts the district's future.",
              "No history or prediction is offered."),
             ("It describes an experiment's method in detail and leaves out its results.",
              "The results are stated.")],
            "The concession comes before the writer's strongest claim."),
        "wic": q("As used in the passage, the word “settles” most nearly means",
            "resolves", "The study does not resolve the bus problem.",
            [("sinks to the bottom of", "Dust settles in that sense; a problem is settled when it is decided."),
             ("moves in and lives in", "A family settles in a town in that sense; a problem is settled "
                                       "when it is decided."),
             ("pays in full", "A customer settles a bill in that sense; the study does not decide the "
                              "question of the buses.")],
            "To settle a problem is to resolve it."),
        "evidence": q("Which finding from the passage most directly answers the objection that teenagers “would just stay up later”?",
            "The students did not go to bed appreciably later.",
            "This addresses bedtime, which is what the objection is about.",
            [("The start of the day moved from 7:50 to 8:45.",
              "This is the policy, not a finding."),
             ("Grades in one class went up by a few points.",
              "This concerns grades, not bedtime."),
             ("Students wore wrist monitors for two weeks.",
              "This is the method.")],
            "The objection is about bedtimes, and bedtimes barely moved."),
    },
]
