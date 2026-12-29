"""Original reading passages and their comprehension questions.

All prose here is original, written for this project. Each single passage yields
five questions (main idea, inference, text structure/purpose, words-in-context,
command of evidence). Paired passages yield cross-text questions.

Distractors are written to be full, plausible statements of length comparable to
the key, so the correct answer does not stand out by length. The builders shuffle
option order (seeded) so the correct choice is not always in the same position.

A question spec is (prompt, [opt0..opt3], correct_index, [rat0..rat3], explanation).
"""
from __future__ import annotations

import random

from .util import mc

PASSAGES = [
    {
        "id": "octopus", "title": "The Color of Thought",
        "text": (
            "An octopus has no bones and, more surprisingly, almost no color of its own. What it has is "
            "control. In well under a second it can flush deep red or fade to the speckled gray of the stone "
            "it is sitting on. Just beneath its skin lie great numbers of tiny sacs of pigment, each one ringed by "
            "muscle. When the muscles pull, a sac is stretched wide and its color shows; when they relax, the "
            "sac shrinks to a dot too small to notice. None of this would be so puzzling except that the "
            "octopus is colorblind. Its eyes have a single kind of light receptor, and it cannot see the hues "
            "it produces. How it matches a background it cannot see in color has not been settled. One clue "
            "is that the skin itself contains the same light-sensitive proteins found in eyes, and some "
            "researchers suspect that the skin senses light directly and helps the animal build a disguise it "
            "will never see."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["The octopus changes color through a muscular pigment system it cannot itself see.",
             "The octopus relies on its keen color vision to match the exact colors of its surroundings.",
             "The octopus changes color mainly to communicate with other nearby octopuses.",
             "The octopus shifts color slowly, building up a disguise over many minutes."],
            0,
            ["Correct. The passage centers on the surprising mechanism of color change in a colorblind animal.",
             "The passage says the octopus is colorblind, not keen-sighted.",
             "Communication between octopuses is never mentioned.",
             "The change happens in under a second, not over many minutes."],
            "The passage builds toward the paradox of an animal that produces colors it cannot perceive."),
        "inference": (
            "It can reasonably be inferred from the passage that the octopus's color change is",
            ["produced by muscles widening sacs of pigment beneath the skin",
             "controlled by the light-sensitive proteins in its eyes",
             "slower against speckled stone than against plain sand",
             "perceptible to the octopus itself but not to other animals"],
            0,
            ["Correct. The passage states muscles widen the sacs to reveal color.",
             "The proteins are a clue to how it might sense light; the muscles are what change the color.",
             "The change takes well under a second, and no two backgrounds are compared.",
             "The octopus is colorblind, so it cannot perceive its own colors."],
            "The text directly ties color change to muscles pulling on pigment sacs."),
        "structure": (
            "Which choice best describes the overall structure of the passage?",
            ["It introduces a surprising trait, explains its mechanism, then notes a deeper puzzle.",
             "It states a common belief about octopuses, then reports an experiment that disproves it.",
             "It compares the skin of the octopus with its eyes, then explains how both evolved.",
             "It describes one octopus on one afternoon, then draws a lesson about disguise."],
            0,
            ["Correct. The passage moves from a striking fact to a mechanism to the colorblindness paradox.",
             "No experiment is described, and the passage does not set out to disprove a belief.",
             "Skin and eyes are compared only at the end, and nothing is said about how they evolved.",
             "The passage speaks of octopuses in general and never follows a single animal."],
            "The passage's purpose is to explain and then deepen a surprising fact, not to argue or instruct."),
        "wic": (
            "As used in the passage, the word “flush” most nearly means",
            ["become suffused with color", "rinse clean with water",
             "discard or empty out", "grow red with embarrassment"],
            0,
            ["Correct. The octopus's skin fills with red color.",
             "You flush a pipe in that sense, with water; here a color spreads across the skin.",
             "You flush something away in that sense, but the octopus is gaining color, not losing something.",
             "People flush from embarrassment, but the octopus is matching a stone."],
            "In context, to 'flush deep red' means to fill with color."),
        "evidence": (
            "Which detail best supports the idea that the octopus cannot perceive its own display?",
            ["the statement that the octopus is colorblind and cannot see the hues it makes",
             "the statement that the octopus has no bones and almost no color of its own",
             "the statement that its color can appear or fade in well under a second",
             "the statement that each sac of pigment is ringed by a band of muscle"],
            0,
            ["Correct. Colorblindness directly explains why it cannot see the hues it makes.",
             "Lacking bones is unrelated to perceiving color.",
             "Speed of change does not address perception.",
             "The muscle ring explains how color appears, not whether the animal sees it."],
            "The claim about perception is supported specifically by the detail that the animal is colorblind."),
    },
    {
        "id": "press", "title": "Letters of Lead",
        "text": (
            "Before the 1450s, a book in Europe was copied by hand, and a long one could occupy a scribe "
            "for a year. Johannes Gutenberg, a goldsmith in Mainz, changed that arithmetic. He cast "
            "individual letters in metal, so that a printer could arrange them into a page, print a few "
            "hundred copies, and then break the page up and use the same letters for the next one. It is "
            "easy to overstate how fast things changed. The cost of a book did not fall overnight, "
            "Gutenberg himself ended up all but bankrupt, and some scholars still prized handwritten "
            "volumes a generation later. But within fifty years, presses across the continent had produced "
            "millions of books. Ideas that had crept from city to city in a traveler's bag now went out by "
            "the cartload, and a reader in Kraków could hold the same words, on the same page, as a reader "
            "in Lisbon."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Gutenberg's reusable metal type made books far easier to reproduce and to spread.",
             "Handwritten books remained more beautiful and more highly valued than any printed book.",
             "The price of books dropped instantly once Gutenberg's printing press appeared.",
             "Scribes abandoned their work as soon as the first printing presses were built."],
            0,
            ["Correct. The passage emphasizes how reusable type transformed the reproduction and reach of books.",
             "Beauty of handwriting is not the passage's claim.",
             "The passage explicitly says costs did not fall overnight.",
             "It notes scholars still prized handwritten volumes, so scribes did not vanish at once."],
            "The passage frames the press as a turning point in how widely texts could circulate."),
        "inference": (
            "The passage most strongly suggests that, before Gutenberg, identical copies of a text were",
            ["rare, because each copy had to be written out separately by hand",
             "common, since nearly every European town had its own busy copyists",
             "made only when a book was short enough to finish quickly",
             "of interest only to scholars who traveled between cities"],
            0,
            ["Correct. A long book could take a scribe a year, and the passage treats the same words on "
             "the same page in two cities as something new.",
             "The passage implies the opposite of commonness.",
             "Long books were copied too, though one could take a year.",
             "Ideas moved between cities before printing, but the passage does not say that only travelers "
             "cared for copies."],
            "The contrast the passage draws implies hand-copied texts were neither fast nor uniform."),
        "structure": (
            "The author notes that 'the cost of a book did not fall overnight' primarily to",
            ["qualify the idea of instant change before describing the long-term effect",
             "show that printed books were at first of poorer quality",
             "explain why scribes went on finding work for years",
             "introduce a comparison of old and new book prices"],
            0,
            ["Correct. The detail tempers the idea of an immediate revolution before noting the long-term effect.",
             "The quality of the first printed books is not discussed.",
             "The passage does not follow what became of the scribes.",
             "No prices are given or compared."],
            "The clause adds nuance, acknowledging change was real but gradual."),
        "wic": (
            "As used in the passage, the word “crept” most nearly means",
            ["moved slowly", "came into view a little at a time", "crawled on hands and knees", "frightened people"],
            0,
            ["Correct. Ideas moved slowly from city to city before the press.",
             "A shape can creep into view, but the sentence is about how fast ideas traveled.",
             "A baby creeps in that sense; the ideas went in a traveler's bag.",
             "Something creepy frightens people, but crept describes how the ideas moved."],
            "Set against going out 'by the cartload,' 'crept' conveys slow movement."),
        "evidence": (
            "Which detail best supports the idea that printing dramatically increased the number of books?",
            ["the statement that within fifty years presses had produced millions of books",
             "the statement that copying a single book by hand could occupy a scribe for a year",
             "the statement that some scholars still prized their handwritten volumes",
             "the statement that Gutenberg cast each individual letter out of metal"],
            0,
            ["Correct. The figure of millions in fifty years directly shows the surge in output.",
             "This describes the old method, not the increase.",
             "This shows continued demand for manuscripts, not the scale of printing.",
             "This explains the method but not the resulting quantity."],
            "The claim about volume is supported by the 'millions of books' figure."),
    },
    {
        "id": "tardigrade", "title": "The Survivor",
        "text": (
            "The tardigrade is no bigger than a grain of sand and looks slightly comical, a plump tube plodding "
            "along on eight stubby legs. Many kinds live in the film of water on moss, and moss dries out. When "
            "that happens the animal pulls in its legs, loses nearly all of its water, and shrivels into a husk "
            "called a tun. A tun does not eat, move, or do anything. Yet it can survive a short spell of boiling "
            "heat, cold far below any winter on Earth, the vacuum of space, and doses of radiation that would "
            "kill nearly any other animal. Years later, a drop of water can revive it. How the cells survive "
            "being dried is still being worked out. One clue is a set of proteins, found only in tardigrades, "
            "that seem to harden into a kind of glass as the water leaves, cradling the delicate structures "
            "inside each cell until it returns."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["The tardigrade survives extreme conditions by drying into a form that water can revive.",
             "The tardigrade needs moss in order to live, since moss always holds a film of water.",
             "The tardigrade was sent into space so that scientists could find out how much radiation an animal can bear.",
             "Scientists now understand how the tardigrade protects its cells when it dries out."],
            0,
            ["Correct. The passage follows the animal as it dries up, lists what it can endure in that state, and asks how it comes back.",
             "The passage says that moss dries out. Its subject is how the animal gets through that.",
             "The vacuum of space is one item in a list of things it can survive, and no such mission is described.",
             "The passage says that this 'is still being worked out.'"],
            "The passage follows the animal as it dries up, lists what it can endure in that state, and asks how it comes back."),
        "inference": (
            "It can reasonably be inferred that a tardigrade in the form of a tun is",
            ["alive, though it shows almost no sign of life.",
             "dead, although its body does not decay.",
             "asleep, and ready to wake up when it needs to eat again.",
             "growing slowly inside a hard shell."],
            0,
            ["Correct. It neither eats nor moves, and yet a drop of water can revive it years later, so it was never dead.",
             "A dead animal could not be revived by a drop of water.",
             "Water revives it, not hunger, and it can go without food for years.",
             "It shrinks as it dries, and nothing is said about growth."],
            "It neither eats nor moves, and yet a drop of water can revive it years later, so it was never dead."),
        "structure": (
            "Which choice best describes the overall structure of the passage?",
            ["It introduces an animal, tells what it can survive, and then gives a clue to how it does so.",
             "It introduces an animal, compares it with a close relative, and then explains how the two differ.",
             "It describes an experiment, reports the result, and then questions the way it was done.",
             "It states a common belief about an animal, shows that it is false, and then explains how it began."],
            0,
            ["Correct. The animal comes first, then the list of heat, cold, and radiation, and last the proteins that may protect it.",
             "No other animal is described.",
             "The passage gives findings but does not follow one experiment.",
             "No common belief is mentioned."],
            "The animal comes first, then the list of heat, cold, and radiation, and last the proteins that may protect it."),
        "wic": (
            "As used in the passage, the word “cradling” most nearly means",
            ["holding safely",
             "rocking to sleep",
             "slowly crushing",
             "washing clean"],
            0,
            ["Correct. The proteins seem to guard the structures inside each cell while the water is gone.",
             "A cradle does this for a baby, but the sentence is about protection, not sleep.",
             "Crushing would destroy the structures; the proteins help them to last.",
             "The water has left the cell, so nothing is being washed."],
            "The proteins seem to guard the structures inside each cell while the water is gone."),
        "evidence": (
            "Which detail from the passage best supports the claim that a tun can last for a long time?",
            ["A drop of water can bring it back years later.",
             "It loses nearly all of its water as it dries.",
             "Its cells hold proteins that no other animal has.",
             "It pulls in its eight legs when the moss dries out."],
            0,
            ["Correct. If it can be revived after years, it has lasted for years.",
             "This tells how a tun forms, not how long it lasts.",
             "This may help to explain why it lasts, but it gives no length of time.",
             "This is the first step in becoming a tun."],
            "If it can be revived after years, it has lasted for years."),
    },
    {
        "id": "violin", "title": "The Borrowed Violin",
        "text": (
            "Nadia had practiced all year on a school violin so battered that two of its pegs slipped during "
            "every lesson. An hour before the recital her teacher handed her a loaner, and she nearly refused "
            "it. The varnish was the color of tea. It felt wrong to play something that fine. She tuned it "
            "anyway, and when she drew the bow across the strings the sound was so much bigger than she "
            "expected that she stopped and looked at her teacher, who was busy with someone else. On stage, "
            "notes she had fought for all year arrived easily, each one where she put it. Afterward she laid "
            "the violin back in its case and fastened the two small latches. She thought about the school "
            "instrument and its slipping pegs, and it occurred to her for the first time that a year of "
            "wrestling with that one was the reason this one had seemed easy."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["Playing a fine violin shows Nadia how much a year with a poor one has taught her.",
             "Playing a fine violin shows Nadia that she cannot play well on a poor one.",
             "Nadia is hurt that her teacher is too busy to listen to her play.",
             "After the recital, Nadia decides to give up the school violin and buy a fine one of her own."],
            0,
            ["Correct. The recital goes easily, and in the last sentence she sees that the year of wrestling with the school violin is the reason.",
             "The last sentence gives credit to the poor one: a year with it is why the fine one 'seemed easy.'",
             "The teacher is 'busy with someone else,' but nothing says that Nadia is hurt.",
             "She thinks about the school violin with new respect and makes no plan to buy another."],
            "The recital goes easily, and in the last sentence she sees that the year of wrestling with the school violin is the reason."),
        "inference": (
            "It can reasonably be inferred that Nadia almost refused the loaner because she",
            ["felt that it was too good for her.",
             "was afraid that its pegs would slip.",
             "had no time to learn how it worked.",
             "thought that its sound was too big."],
            0,
            ["Correct. 'It felt wrong to play something that fine.'",
             "It was the school violin whose pegs slipped.",
             "She had only an hour, but the reason given is how fine the violin was.",
             "She learns how big the sound is only after she has taken it."],
            "'It felt wrong to play something that fine.'"),
        "structure": (
            "Which choice best describes the overall structure of the passage?",
            ["A character hesitates, is surprised by what happens, and then sees the reason for it.",
             "A character fails at something, practices it for a year, and then succeeds.",
             "A character receives a piece of advice, ignores it, and then is sorry.",
             "A character looks back on a recital of long ago and then prepares herself to play in the next one."],
            0,
            ["Correct. Nadia nearly refuses the violin, the hard notes come easily, and afterward she understands why.",
             "The year of practice comes before the story begins, and no failure is described.",
             "The teacher hands her a violin and gives no advice.",
             "The recital happens during the passage, and no other is mentioned."],
            "Nadia nearly refuses the violin, the hard notes come easily, and afterward she understands why."),
        "wic": (
            "As used in the passage, the word “drew” most nearly means",
            ["pulled",
             "sketched",
             "attracted",
             "concluded"],
            0,
            ["Correct. She pulled the bow across the strings to make a sound.",
             "That is the sense for a pencil and paper, not for a bow.",
             "A concert can draw a crowd, but here the word tells what she did with the bow.",
             "A person can draw a conclusion; a bow is moved by hand."],
            "She pulled the bow across the strings to make a sound."),
        "evidence": (
            "Which detail from the passage best supports the idea that Nadia played better on the borrowed violin?",
            ["Notes she had fought for all year came easily.",
             "She stopped and looked at her teacher.",
             "Its varnish was the color of tea.",
             "She fastened the two small latches on its case."],
            0,
            ["Correct. The same notes had been hard for her on the school violin, so her playing was better on this one.",
             "This shows her surprise at the sound, not how well she played.",
             "The color of a violin says nothing about her playing.",
             "This happens after the recital is over."],
            "The same notes had been hard for her on the school violin, so her playing was better on this one."),
    },
    {
        "id": "birdsong", "title": "Songs With Accents",
        "text": (
            "A white-crowned sparrow raised near San Francisco does not sing quite like one raised a hundred "
            "miles up the coast. The basic melody is the same, but the trills and buzzes at the end differ "
            "from place to place, and biologists who know the birds can tell where a recording was made. They "
            "call these local versions song dialects. A young male picks up his dialect by listening to adult "
            "males during a brief window in his first months, well before he sings a note himself. A bird "
            "that hears no song in that window, as experiments with hand-raised chicks have shown, grows up "
            "to sing a thin, simplified tune and never corrects it. The dialects are not fixed. They drift "
            "over generations, much as human accents do, and a recording made decades ago can sound subtly "
            "foreign when it is played back to the birds now singing in the same meadow."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Sparrows learn local song dialects that vary by place and shift across generations.",
             "Every white-crowned sparrow sings exactly the same unchanging song wherever it lives.",
             "Sparrows are born already knowing the full song they will sing as adults.",
             "Sparrows change their songs during their lives to match the birds around them."],
            0,
            ["Correct. The passage explains learned, place-based dialects that change over generations.",
             "The passage stresses variation, not sameness.",
             "Birds must learn the song; they are not born knowing it.",
             "A bird learns its song in its first months; the change happens over generations, not in one life."],
            "The passage's through-line is learned, drifting song dialects."),
        "inference": (
            "It can reasonably be inferred that a sparrow's ability to learn a full song depends on",
            ["hearing adult song during a brief window early in its life",
             "practicing aloud during its first weeks of life",
             "the number of different dialects sung in the region",
             "hearing recordings of songs from past decades"],
            0,
            ["Correct. A bird that hears no song in that window sings only a thin tune.",
             "The listening comes first, 'well before he sings a note himself.'",
             "A bird learns the dialect it hears; how many others there are is not said to matter.",
             "The old recordings are played to show how dialects drift, not to teach young birds."],
            "The passage ties full song to exposure during the early learning window."),
        "structure": (
            "The comparison to human accents primarily serves to",
            ["help readers understand how song dialects can drift over time",
             "show that birds learn songs as fast as children learn words",
             "argue that birdsong should be counted as a true language",
             "suggest that accents near San Francisco are changing quickly"],
            0,
            ["Correct. The analogy clarifies generational drift in song.",
             "The comparison is about change over generations, not about how fast anyone learns.",
             "The passage calls the local versions dialects but does not argue that birdsong is a language.",
             "The city is named only as a place where sparrows live; nothing is said about how its people talk."],
            "The accent comparison is an explanatory analogy for drift."),
        "wic": (
            "As used in the passage, the word “drift” most nearly means",
            ["change gradually", "float on water", "pile up like snow", "fall asleep"],
            0,
            ["Correct. Dialects change gradually over generations.",
             "A boat drifts in that sense; here it is the songs that become a little different.",
             "Snow drifts in that sense; a song has nothing to heap up.",
             "A person drifts off to sleep, but the dialects are said to change, not to stop."],
            "Here 'drift' means to change slowly over time."),
        "evidence": (
            "Which detail best supports the claim that song is learned rather than innate?",
            ["the detail that a bird hearing no song early on sings only a thin, simplified tune",
             "the detail that the basic melody stays roughly the same from one region to the next",
             "the detail that a decades-old recording may sound subtly foreign today",
             "the detail that white-crowned sparrows make their homes in open meadows"],
            0,
            ["Correct. Deprivation of song leading to a poor tune shows learning is required.",
             "Shared melody alone does not prove learning.",
             "Drift over decades concerns change, not whether song is learned.",
             "Habitat does not address learning."],
            "The deprivation result is the key evidence that song is learned."),
    },
    {
        "id": "sleep", "title": "The Night Shift of the Brain",
        "text": (
            "Sleep can look like idleness, but the brain is busy during it. In deep sleep, slow waves of "
            "electrical activity sweep across the cortex, and researchers think these waves help move the "
            "day's memories into longer-term storage. The evidence is fairly direct. In one line of "
            "experiments, students who slept after studying a list of words remembered more of them than "
            "students who stayed awake for the same number of hours. Sleep may also clear away molecular "
            "waste that builds up in the brain while we are awake; in mice, at least, the fluid that rinses "
            "brain tissue flows much faster during sleep. None of this means that more sleep is always "
            "better. In large surveys the relationship follows a curve, with both too little and too much "
            "linked to poorer performance, and nobody is sure whether long sleep causes problems or merely "
            "accompanies them. What the studies agree on is that the brain needs enough, at the right times."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["Sleep is an active process that supports memory and brain upkeep, in the right amount.",
             "Staying awake for longer stretches reliably improves a person's memory of new material.",
             "The brain is just as active in deep sleep as it is during the day.",
             "The more hours a person sleeps each night, the better that person performs."],
            0,
            ["Correct. The passage presents sleep as active and beneficial within an optimal range.",
             "The experiment shows the opposite of this claim.",
             "The passage calls the sleeping brain busy but does not measure it against the waking one.",
             "The passage links too much sleep, as well as too little, to poorer performance."],
            "The passage's balanced claim is that sleep actively helps the brain, but only in adequate amounts."),
        "inference": (
            "The passage suggests that the link between sleep and performance is",
            ["strongest at a moderate amount rather than at either extreme",
             "strongest when a person sleeps as little as they possibly can",
             "essentially unrelated to how well a person remembers things",
             "exactly the same for every person regardless of timing or amount"],
            0,
            ["Correct. The 'curve' detail implies a moderate optimum.",
             "Too little sleep is linked to poorer performance.",
             "The passage ties sleep to memory consolidation.",
             "It mentions 'the right times,' implying timing matters."],
            "The curve description implies a middle optimum, not an extreme."),
        "structure": (
            "The author includes the word-list experiment mainly to",
            ["provide concrete evidence that sleep helps the brain store memories",
             "advise students to do their studying in the evening",
             "show how few words students remember from a list",
             "compare the effects of a long sleep and a short one"],
            0,
            ["Correct. The experiment supports the memory-consolidation claim.",
             "The passage draws no advice from the result.",
             "What matters is the difference between the two groups, not how many words anyone kept.",
             "One group slept and the other stayed awake; the length of sleep was not tested."],
            "The experiment functions as supporting evidence."),
        "wic": (
            "As used in the passage, the word “clear” most nearly means",
            ["remove", "make transparent", "earn as profit", "leap over"],
            0,
            ["Correct. Sleep removes molecular waste.",
             "A liquid clears in that sense; here the waste is taken away.",
             "A business clears a sum in that sense; the brain is getting rid of something.",
             "A horse clears a fence in that sense; nothing in the brain is being jumped."],
            "To 'clear away molecular waste' is to remove it."),
        "evidence": (
            "Which detail best supports the claim that sleep aids memory?",
            ["the finding that students who slept after studying recalled more words than those kept awake",
             "the statement that, during deep sleep, waves of electrical activity sweep across the cortex",
             "the statement that sleep may also clear away molecular waste from the brain",
             "the statement that the sleep-performance relationship appears to follow a curve"],
            0,
            ["Correct. The comparison of sleepers to non-sleepers directly supports the memory claim.",
             "The waves describe a mechanism, not the memory outcome.",
             "Waste clearance is a separate benefit.",
             "The curve concerns amount, not the memory result itself."],
            "The strongest support is the experimental comparison of recall."),
    },
    {
        "id": "soil", "title": "Gifts of the Volcano",
        "text": (
            "It seems strange that anyone would farm in the shadow of a volcano, but a great many people do. "
            "The slopes of Etna in Sicily are covered with vineyards and orchards; thousands of people live on the flanks of Merapi, on Java. The reason is "
            "underfoot. When a volcano erupts, it scatters ash rich in minerals such as potassium and "
            "phosphorus, and over years that ash breaks down into unusually fertile soil. Crops planted in it "
            "grow well, which is why slopes near certain volcanoes are crowded with farms and villages. The "
            "bargain is an uneasy one, since the same mountain that feeds the fields can bury them. Farmers "
            "weigh a harvest they can count on every year against a danger that may not arrive in their "
            "lifetimes, and generation after generation, many of them stay."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["Volcanic ash makes such fertile soil that many farmers accept the danger.",
             "Volcanoes are much less dangerous to nearby farms and villages than most people suppose.",
             "Farmers near volcanoes stay because they do not know how dangerous the mountains are.",
             "Volcanic ash feeds crops better than any other kind of fertilizer does."],
            0,
            ["Correct. The passage explains where the good soil comes from and then why people stay near a mountain that could bury their fields.",
             "The passage says that the mountain can bury the fields.",
             "They 'weigh' the danger against the harvest, so they know about it.",
             "The soil is called unusually fertile, but no fertilizers are compared."],
            "The passage explains where the good soil comes from and then why people stay near a mountain that could bury their fields."),
        "inference": (
            "It can reasonably be inferred that most farmers near a volcano",
            ["accept a known risk in return for good soil.",
             "expect the mountain to erupt while they are alive.",
             "hope for small eruptions to feed their fields.",
             "would leave if they could afford land elsewhere."],
            0,
            ["Correct. They set a harvest that comes every year against a danger that may never come in their lifetimes.",
             "The passage says that the danger 'may not arrive in their lifetimes.'",
             "Ash does feed the soil over the years, but an eruption is described as a danger.",
             "Many families stay for generations, because the land they have is so good."],
            "They set a harvest that comes every year against a danger that may never come in their lifetimes."),
        "structure": (
            "The sentence that begins 'The bargain is an uneasy one' marks a shift from",
            ["describing a benefit to pointing out a danger.",
             "describing the ash to explaining how it becomes soil.",
             "describing one volcano to describing another.",
             "praising the farmers to finding fault with them."],
            0,
            ["Correct. Up to that point the passage explains the good soil. The sentence then says that the same mountain can bury the fields.",
             "That explanation comes earlier, when the ash breaks down over the years.",
             "Etna and Merapi are both named near the start.",
             "The passage explains their choice and does not blame them for it."],
            "Up to that point the passage explains the good soil. The sentence then says that the same mountain can bury the fields."),
        "wic": (
            "As used in the passage, the word “scatters” most nearly means",
            ["spreads widely", "frightens away", "destroys completely", "collects together"],
            0,
            ["Correct. The eruption spreads ash widely.",
             "Nothing is being frightened.",
             "It spreads ash, not destroys it.",
             "Scattering is the opposite of collecting."],
            "To scatter ash is to spread it over a wide area."),
        "evidence": (
            "Which detail best supports the claim that volcanic regions attract dense settlement?",
            ["the statement that slopes near certain volcanoes are crowded with farms and villages",
             "the statement that erupting volcanoes scatter ash rich in minerals such as potassium and phosphorus",
             "the statement that the same mountain that feeds the fields can also threaten them",
             "the statement that the scattered ash takes years to break down into soil"],
            0,
            ["Correct. 'Crowded with farms and villages' directly shows dense settlement.",
             "Mineral content explains fertility, not settlement density.",
             "The threat detail concerns risk, not attraction.",
             "Breakdown time does not address settlement."],
            "Settlement density is shown by the 'crowded' detail."),
    },
    {
        "id": "bicycle", "title": "The Machine That Walked",
        "text": (
            "The earliest ancestor of the bicycle had no pedals at all. Built in Germany in 1817, it was a "
            "wooden frame on two wheels that a rider straddled and pushed along with the feet, like walking "
            "while seated. The rutted roads of the day made it hard to balance, some towns banned it from "
            "footpaths, and in a few years it had faded. Decades passed before inventors added pedals, at first "
            "fixed to the front wheel, then a chain that drove the rear one, then air-filled tires that smoothed "
            "the ride. Each change drew new riders, and by the 1890s the bicycle had become a craze. It offered "
            "something rare for the time: independent travel that needed no horse and no rails. For many people, "
            "above all for women, who had seldom been able to go anywhere alone, the machine widened the "
            "boundaries of daily life."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["A machine that failed at first was improved until it gave many people a new freedom.",
             "The first bicycle failed because its inventor did not think to give it pedals.",
             "The bicycle became popular once towns had smoothed their roads and opened their footpaths.",
             "The bicycle was invented so that women would be able to travel alone."],
            0,
            ["Correct. The passage goes from the machine of 1817, which soon faded, through pedals, chain, and tires to the riders of the 1890s.",
             "Bad roads and bans ended its first success, and the passage is about much more than that.",
             "The passage gives the credit to changes in the machine, such as tires that smoothed the ride.",
             "That is what it came to mean for many women, not the reason that it was made."],
            "The passage goes from the machine of 1817, which soon faded, through pedals, chain, and tires to the riders of the 1890s."),
        "inference": (
            "It can reasonably be inferred that the popularity of the bicycle in the 1890s depended on",
            ["improvements made over several decades.",
             "a shortage of horses and trains.",
             "new laws that let riders use the footpaths.",
             "a return to the design of 1817."],
            0,
            ["Correct. Pedals, a chain, and air-filled tires came one after another, and 'each change drew new riders.'",
             "The bicycle needed neither, but nothing says that they were scarce.",
             "Bans are mentioned for the first machine, and no later law is mentioned.",
             "The machine of the 1890s had pedals, a chain, and air-filled tires, which the first one lacked."],
            "Pedals, a chain, and air-filled tires came one after another, and 'each change drew new riders.'"),
        "structure": (
            "Which choice best describes the overall structure of the passage?",
            ["It follows one invention through its changes and ends with what it meant to its riders.",
             "It begins with a popular craze and then goes back in time to explain how it started.",
             "It compares two inventions and ends by saying which of them was the better one.",
             "It describes a problem with the roads and ends by telling how it was solved."],
            0,
            ["Correct. The dates and the added parts run in order, and the last sentence turns to the people, women above all.",
             "The craze comes near the end; the passage begins with the first machine.",
             "There is one invention, which keeps changing.",
             "The roads are only one reason that the first machine faded."],
            "The dates and the added parts run in order, and the last sentence turns to the people, women above all."),
        "wic": (
            "As used in the passage, the word “widened” most nearly means",
            ["expanded",
             "marked",
             "smoothed",
             "guarded"],
            0,
            ["Correct. The machine let people go farther than they had been able to before.",
             "A boundary can be marked, but the bicycle moved these boundaries outward.",
             "The tires smoothed the ride. The boundaries of daily life grew.",
             "A guarded boundary keeps people in; the bicycle let them out."],
            "The machine let people go farther than they had been able to before."),
        "evidence": (
            "Which detail from the passage best supports the idea that the bicycle offered an unusual kind of freedom?",
            ["It could be ridden without a horse or a railroad.",
             "It was at first pushed along with the feet.",
             "It had become a craze by the 1890s.",
             "It was given a chain that drove the rear wheel."],
            0,
            ["Correct. Riders could go where they liked without depending on either, which the passage calls 'rare for the time.'",
             "This tells how the first machine worked, not what later riders gained.",
             "This shows how popular it was, but not why.",
             "This is one of the changes, not what riders could do because of them."],
            "Riders could go where they liked without depending on either, which the passage calls 'rare for the time.'"),
    },
    {
        "id": "microplastic", "title": "Small Pieces, Wide Reach",
        "text": (
            "Plastic does not go away; it gets smaller. Sunlight makes a bottle or a bag brittle, waves knock it "
            "about, and it breaks into fragments, and the fragments into smaller ones, until many are too tiny "
            "for us to see. These microplastics have turned up in river water, in Arctic ice, and in the bodies "
            "of fish and birds. They have been found in table salt and in human blood. Because the particles are "
            "so small and so widely spread, filtering them out of the ocean is nearly impossible. What they do "
            "to a body is another matter. Researchers caution that the effects on health are not yet clear, and "
            "they warn against easy conclusions in either direction. The practical point does not depend on "
            "settling that. Once a bag has had time to shatter into pieces no net can catch, nothing can be done "
            "about it, so the cheapest fix is also the simplest one: keep the plastic out of the environment in "
            "the first place."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["Plastic breaks into pieces that cannot be gathered up again, so it is best kept from getting loose.",
             "The effects of microplastics on health are not yet known, so it is too early to do anything about them.",
             "Microplastics have been found in human blood, so they must be harmful to people.",
             "Plastic is broken down by sunlight and waves, so in time it disappears from the ocean."],
            0,
            ["Correct. The passage shows how small and how scattered the pieces become and concludes that prevention is 'the cheapest fix.'",
             "The author says that 'the practical point does not depend on settling that.'",
             "Researchers 'warn against easy conclusions in either direction.'",
             "The first sentence says that it 'does not go away; it gets smaller.'"],
            "The passage shows how small and how scattered the pieces become and concludes that prevention is 'the cheapest fix.'"),
        "inference": (
            "The passage most strongly suggests that researchers who study microplastics and health",
            ["do not have enough evidence to say how harmful they are.",
             "expect to show before long that they are very dangerous.",
             "agree that they are harmless in small amounts.",
             "think that cleaning the ocean matters more than health."],
            0,
            ["Correct. They say that the effects 'are not yet clear' and warn against deciding too soon, one way or the other.",
             "They warn against easy conclusions in either direction, and that includes this one.",
             "Nothing says that they agree on this; they call the effects unclear.",
             "The researchers are not said to compare the two."],
            "They say that the effects 'are not yet clear' and warn against deciding too soon, one way or the other."),
        "structure": (
            "The last sentence of the passage mainly serves to",
            ["argue for a course of action that follows from the facts.",
             "answer the question about health raised earlier in the passage.",
             "introduce a new fact about how plastic breaks apart.",
             "admit that nothing at all can be done about plastic."],
            0,
            ["Correct. Because the pieces cannot be caught once they are made, the author says to stop the plastic before that.",
             "The author leaves that question open and says that the point does not depend on it.",
             "How plastic breaks apart is explained at the start.",
             "Nothing can be done about pieces already made, but the sentence goes on to name a fix."],
            "Because the pieces cannot be caught once they are made, the author says to stop the plastic before that."),
        "wic": (
            "As used in the passage, the word “settling” most nearly means",
            ["finding the answer to",
             "sinking to the bottom of",
             "calming down",
             "paying what is owed for"],
            0,
            ["Correct. The effects on health are 'not yet clear,' and the practical point does not have to wait until they are.",
             "Sand settles in still water, but it is a question that is being settled here.",
             "Medicine can settle a stomach. An open question is not upset; it has no answer yet.",
             "A person settles a bill, but nobody owes anything here."],
            "What is still to be settled is the question of health, and to settle a question is to find its answer."),
        "evidence": (
            "Which detail from the passage best supports the claim that microplastics are widespread?",
            ["They have turned up in rivers, in Arctic ice, and in human blood.",
             "They form when sunlight makes a bag or a bottle brittle.",
             "They may break down into pieces too tiny to see.",
             "Their effects on health are not yet clear."],
            0,
            ["Correct. Places so far apart and so different would not all hold them unless they had spread very widely.",
             "This tells how they are made, not how far they have gone.",
             "This tells how small they are, not where they are found.",
             "This is about what they do, not where they are."],
            "Places so far apart and so different would not all hold them unless they had spread very widely."),
    },
    {
        "id": "alexandria", "title": "A House for Every Book",
        "text": (
            "The library at Alexandria, founded under the Ptolemies in the third century BCE, aimed at something "
            "audacious: a copy of every book in the world. The methods were not gentle. Ships docking at the "
            "harbor were searched, and any scrolls aboard were taken to be copied; ancient writers say the "
            "library sometimes kept the original and sent the copy back to the ship. Scholars came from "
            "distant lands to read, argue, and write, on a royal salary, and the collection may have held "
            "hundreds of thousands of scrolls. We know less than we would like about how the library "
            "declined. The popular story has it burning in a single great fire, and the usual suspects are "
            "Julius Caesar, a Christian mob, or an Arab general, depending on who is telling it. What the "
            "evidence suggests is a slow loss across centuries, as funding shrank and scholars were expelled. The idea behind it lasted longer than the scrolls did. "
            "People have kept trying to build one place that holds everything."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["The library pursued a sweeping goal of universal knowledge whose ideal outlived it.",
             "The library was destroyed in a single, well-documented, and sudden great fire.",
             "The library held more scrolls than any collection has held since.",
             "The library fell because its way of collecting books made it enemies."],
            0,
            ["Correct. The passage stresses the ambition of universal collection and the lasting power of that idea.",
             "The passage says the single-fire story oversimplifies a slow decline.",
             "Its size is given only as hundreds of thousands of scrolls, with no comparison.",
             "The passage blames shrinking funds and the loss of its scholars."],
            "The passage's emphasis is the ambitious ideal and its endurance, not a single dramatic end."),
        "inference": (
            "It can reasonably be inferred that the library obtained many of its scrolls by",
            ["copying texts that happened to arrive aboard ships at the harbor",
             "buying them from the scholars who came there to work",
             "trading its spare copies with libraries in other lands",
             "asking living writers to send a copy of each new work"],
            0,
            ["Correct. Scrolls aboard docking ships were searched and copied.",
             "The scholars came to read, argue, and write; nothing says that they sold scrolls.",
             "No exchange with another library is described.",
             "No request to writers is mentioned."],
            "The ship-copying practice explains how the collection grew."),
        "structure": (
            "The author mentions the 'single great fire' story primarily to",
            ["correct a popular belief that oversimplifies what happened",
             "explain why hardly any of its scrolls survive",
             "decide which of three suspects was to blame",
             "show how famous the library was in its own time"],
            0,
            ["Correct. The passage says that story oversimplifies a slow loss.",
             "The passage goes on to describe a slow loss, so the fire is not offered as the explanation.",
             "The suspects are named to show that the story changes with the teller; none is chosen.",
             "The story concerns how the library ended, not how well known it was."],
            "The fire reference serves to debunk an oversimplification."),
        "wic": (
            "As used in the passage, the word “audacious” most nearly means",
            ["boldly ambitious", "carelessly rushed", "quietly modest", "openly dishonest"],
            0,
            ["Correct. Gathering every book is a boldly ambitious goal.",
             "The plan was bold, but searching every ship was careful work.",
             "The aim is the opposite of modest.",
             "Keeping the originals may have been sharp practice, but the word describes the aim, a copy "
             "of every book."],
            "An 'audacious' aim is a boldly ambitious one."),
        "evidence": (
            "Which detail best supports the claim that the library's decline is poorly understood?",
            ["the statement that we know less than we would like about how the library declined",
             "the statement that scrolls aboard docking ships were searched and then copied",
             "the statement that scholars came from distant lands to read, argue, and write",
             "the statement that the collection may have held several hundred thousand scrolls in all"],
            0,
            ["Correct. This statement directly expresses limited knowledge of the decline.",
             "Copying scrolls concerns growth, not decline.",
             "Visiting scholars do not address the decline.",
             "Collection size does not address the decline."],
            "The uncertainty claim is stated directly in that sentence."),
    },
    {
        "id": "fog", "title": "Catching Water From Air",
        "text": (
            "In a few dry coastal regions, drinking water is harvested from fog. The best-known projects are "
            "in the hills above Chile's Atacama Desert and in southwestern Morocco, places where almost no "
            "rain falls but moist air rolls in from the sea most mornings. Tall mesh nets are strung across "
            "the hillsides. As the fog drifts through, droplets cling to the mesh, merge, and trickle down "
            "into troughs and then into storage tanks. A single large net can collect many liters on a good "
            "day, enough to supplement a village's supply and to spare someone a long walk to a well. The "
            "method is not a cure-all. It works only where fog is frequent and winds are steady, the nets "
            "tear and clog and need upkeep, and in a still, clear week they collect nothing. In the right "
            "place, though, it is hard to think of a cheaper source of clean water: there are no pumps, and "
            "gravity does the delivering."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Fog nets can supply useful drinking water in suitable coastal areas, within real limits.",
             "Fog nets can completely replace every other source of water in any location.",
             "Harvesting water from fog demands complex machinery and a steady supply of electrical power.",
             "Fog nets were a promising idea that still, clear weather has made useless."],
            0,
            ["Correct. The passage presents fog harvesting as useful where conditions fit, while noting limits.",
             "The passage calls it a supplement, not a universal replacement.",
             "It relies on gravity and simple mesh, not complex machinery.",
             "They collect nothing in a still, clear week, but in the right place they are hard to beat."],
            "The balanced claim is that fog nets work well in the right setting but are not a cure-all."),
        "inference": (
            "It can reasonably be inferred that fog harvesting is most practical in places that have",
            ["frequent fog together with steady, reliable winds",
             "rain heavy enough to keep the storage tanks full",
             "clear, still air and strong sunlight all year",
             "hills too steep for roads or pipelines to cross"],
            0,
            ["Correct. The passage says it works only where fog is frequent and winds steady.",
             "The best-known projects are in places where almost no rain falls.",
             "In a still, clear week, the passage says, the nets collect nothing.",
             "The nets stand on hillsides, but nothing is said about roads or pipelines."],
            "Suitability depends on frequent fog and steady wind."),
        "structure": (
            "The sentence beginning 'The method is not a cure-all' mainly serves to",
            ["acknowledge the conditions and upkeep that limit the technique",
             "suggest that the nets should be replaced by wells and pumps",
             "explain why the project in Morocco was given up",
             "describe how villagers divide the work of repair"],
            0,
            ["Correct. It lays out the conditions and upkeep that limit the method.",
             "The passage ends by praising the nets, which need no pumps.",
             "Nothing says that any project was given up.",
             "Upkeep is mentioned, but not who does it."],
            "The sentence concedes the method's limits."),
        "wic": (
            "As used in the passage, the word “cling” most nearly means",
            ["stick", "refuse to give up", "fit tightly", "stay close for comfort"],
            0,
            ["Correct. Droplets stick to the mesh.",
             "That sense fits a belief or a hope that someone will not let go.",
             "That sense fits wet clothing, not drops on a net.",
             "That sense fits a frightened child, not a drop of water."],
            "Droplets that 'cling' stick to the surface."),
        "evidence": (
            "Which detail best supports the claim that fog harvesting can meaningfully add to a water supply?",
            ["the statement that a single large net can collect many liters on a good day",
             "the statement that the mesh nets require regular upkeep to keep working",
             "the statement that the method works only where fog is frequent and winds are steady",
             "the statement that moist air rolls in toward the hillsides from the sea"],
            0,
            ["Correct. The volume collected shows a meaningful contribution.",
             "Upkeep is a limitation, not a benefit.",
             "Frequency is a condition, not the yield.",
             "Incoming moist air explains the source, not the amount collected."],
            "The 'many liters' figure supports the usefulness claim."),
    },
    {
        "id": "mapmaker", "title": "The Edge of the Map",
        "text": (
            "Old maps are full of guesses. Where knowledge ran out, mapmakers filled the blank spaces with "
            "mountain ranges nobody had seen and coastlines that bent the wrong way; California was drawn "
            "as an island for more than a century. Some added sea monsters, copied from books that passed "
            "for natural history, and buyers liked a decorated sea. As explorers returned with "
            "measurements, the guesses were slowly corrected, and the monsters disappeared from the "
            "oceans. A finished, accurate map hides all of this. It does not show how long a coast was "
            "wrong before it was right, or who went to look. Every clean line on it was once a question, "
            "and it was settled only when someone sailed past the edge of what was known and came back "
            "with an answer."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Accurate maps were achieved gradually, replacing guesses with hard-won measurements.",
             "Mapmakers cared more about pleasing their buyers than about correcting mistakes.",
             "Old maps were of more use to sailors than the accurate maps that replaced them.",
             "Explorers trusted the maps they were given and seldom checked them."],
            0,
            ["Correct. The passage traces the replacement of guesses by measurements and honors the effort behind it.",
             "Buyers liked the monsters, but the passage goes on to say that the guesses were corrected.",
             "The passage says that the old guesses were wrong; it never says that they helped sailors.",
             "Explorers came back with the measurements that corrected the maps."],
            "The passage's point is the slow, effortful move from guesswork to accuracy."),
        "inference": (
            "It can reasonably be inferred that a 'clean line' on a finished map represents",
            ["a once-open question that exploration eventually answered",
             "a deliberate decoration much like a painted sea monster",
             "a region that, even now, remains completely unknown",
             "a mistake that no later mapmaker ever got around to correcting"],
            0,
            ["Correct. The passage says every clean line 'was once a question,' settled by explorers.",
             "Clean lines replaced decorations, not added them.",
             "Clean lines mark known, corrected regions.",
             "The line marks a settled answer, not an uncorrected mistake."],
            "A clean line stands for a once-open question now resolved."),
        "structure": (
            "The passage develops its main point primarily by",
            ["contrasting early guesswork with the later, corrected knowledge",
             "telling the story of one explorer's voyage from start to finish",
             "defending old mapmakers against the charge of carelessness",
             "explaining why some false maps were trusted longer than others"],
            0,
            ["Correct. It sets blank-space guesses against corrections from exploration.",
             "Explorers appear only as a group, and no single voyage is told.",
             "The passage tells how the guesses came about; it neither blames nor defends the people who "
             "made them.",
             "California is one example in a clause; no two maps are compared."],
            "The structure contrasts early guesses with later corrections."),
        "wic": (
            "As used in the passage, the word “settled” most nearly means",
            ["resolved", "calmed down", "moved to live somewhere", "sank to the bottom"],
            0,
            ["Correct. The question was resolved by an answer.",
             "That sense fits a crowd or a nervous horse, not a question.",
             "That sense fits people who settle in a town, not a question.",
             "That sense fits mud in a glass of water, not a question."],
            "A question that is 'settled' is resolved."),
        "evidence": (
            "Which detail best supports the claim that maps improved as exploration advanced?",
            ["the statement that the guesses were slowly corrected as explorers returned with measurements",
             "the statement that some old maps added sea monsters as a form of decoration",
             "the statement that a finished, accurate map can hide how hard it was to make",
             "the statement that mapmakers filled the blank spaces with mountains they had never actually seen"],
            0,
            ["Correct. Corrections following explorers' measurements show improvement over time.",
             "Decorative monsters do not show improvement.",
             "Hidden difficulty is a reflection, not evidence of improvement.",
             "Imagined mountains describe the early errors, not the improvement."],
            "Improvement is supported by corrections from returning explorers."),
    },
    {
        "id": "honeybee", "title": "Dances in the Dark",
        "text": (
            "A foraging honeybee that finds a rich patch of flowers has no way of simply telling the hive "
            "where to go. It dances instead. On the vertical face of the comb, in the dark, the bee runs a "
            "short straight line while waggling its abdomen, loops back, and runs the line again. Other "
            "foragers crowd in close and follow with their antennae. The angle of the straight run, measured "
            "against the pull of gravity, encodes the direction of the flowers relative to the sun: straight "
            "up the comb means fly toward the sun, and thirty degrees to the right of vertical means thirty "
            "degrees to the right of it. The length of the run signals distance. Karl von Frisch, the "
            "Austrian zoologist who worked this out, tested it by moving feeding dishes and "
            "watching where the recruits turned up. Few of his colleagues believed him at first. An insect "
            "appeared to be using a symbol, and doing it in the dark."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["The honeybee's waggle dance is a symbolic code for a food source's direction and distance.",
             "The honeybee's waggle dance shows how rich in nectar a patch of flowers is.",
             "Honeybees locate rich patches of flowers almost entirely by chance and luck.",
             "The honeybee's waggle dance was understood as soon as it was described."],
            0,
            ["Correct. The passage explains how the dance encodes direction and distance.",
             "The dance gives direction and distance; nothing is said about how it might show richness.",
             "The dance communicates location, not luck.",
             "Few of von Frisch's colleagues believed him at first."],
            "The passage frames the waggle dance as a precise symbolic language."),
        "inference": (
            "It can reasonably be inferred that the angle of the waggle run is meaningful because it",
            ["relates the direction of the food to the position of the sun",
             "shows which bee in the hive found the patch first",
             "points straight at the flowers from inside the hive",
             "tells the other bees how far they will have to fly"],
            0,
            ["Correct. The angle against gravity encodes direction relative to the sun.",
             "Nothing in the dance is said to identify the finder.",
             "The dance is done on a vertical comb in the dark, so the angle has to be translated.",
             "Distance is signaled by the length of the run, not by its angle."],
            "The angle's meaning comes from its relation to the sun's direction."),
        "structure": (
            "The passage is organized mainly by",
            ["describing a behavior and then explaining what it communicates",
             "comparing the honeybee's dance with the dances of other insects",
             "telling the life of a scientist and then listing his discoveries",
             "raising a question about bees and then leaving it unanswered"],
            0,
            ["Correct. It first describes the dance, then decodes its meaning.",
             "Only the honeybee is discussed.",
             "Von Frisch enters only near the end, as the person who worked out the code.",
             "What the dance means is explained in full."],
            "The structure moves from behavior to interpretation."),
        "wic": (
            "As used in the passage, the word “encodes” most nearly means",
            ["represents as information", "locks with a key", "hides forever", "translates aloud into speech"],
            0,
            ["Correct. The angle represents directional information.",
             "A message in code can be shut to outsiders, but the word means putting it into code, not "
             "locking it.",
             "The other bees read the angle and act on it, so nothing stays hidden.",
             "The dance is silent on this point: the message is in the angle, not in a sound."],
            "To 'encode' here is to represent something as information."),
        "evidence": (
            "Which detail best supports the claim that the dance conveys distance?",
            ["the statement that the length of the bee's straight run signals distance",
             "the statement that the bee dances on a vertical comb in total darkness",
             "the statement that other bees crowd around the dancer and follow its movements closely",
             "the statement that an insect appeared to be using a symbol"],
            0,
            ["Correct. Run length signaling distance directly supports the distance claim.",
             "The setting does not address distance.",
             "Followers show interest, not the distance code.",
             "Being a symbol is a general point; it does not say what stands for distance."],
            "Distance is supported by the 'length of the run' detail."),
    },
    {
        "id": "glass", "title": "The Endless Material",
        "text": (
            "Glass can be melted down and remade again and again without losing quality, which is more "
            "than can be said for paper or most plastics. A bottle recycled today can be a bottle again "
            "next month, and again after that, in a loop that in principle never wears out. Compared with "
            "this ideal, reality lags. Much glass still ends up in landfills because collection is uneven "
            "and because mixing colors lowers the value of the recycled material; a batch of clear glass "
            "with green shards in it is of little use to a maker of clear bottles. Glass is also heavy, so "
            "hauling it any distance can cost more than it fetches. Sorting by color at the curb and "
            "keeping glass out of the general trash would let more of it re-enter the loop. The material "
            "is not the obstacle. What needs redesigning is the system around it."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Glass is endlessly recyclable in principle, but flawed systems keep much of it from reuse.",
             "Glass loses a noticeable amount of its quality each time it is recycled again.",
             "Glass is recycled less often than paper because it wears out sooner.",
             "Sorting glass by color costs more than the recycled glass is worth."],
            0,
            ["Correct. The passage contrasts glass's ideal recyclability with system failures.",
             "The passage says glass keeps its quality when remade.",
             "The passage says that glass keeps its quality, which is more than can be said for paper.",
             "It is hauling that can cost more than the glass fetches; sorting is what the passage recommends."],
            "The passage's point is the gap between glass's ideal recyclability and imperfect systems."),
        "inference": (
            "It can reasonably be inferred that mixing glass colors during recycling",
            ["reduces the usefulness, and so the value, of the recycled material",
             "is the reason that so much glass is never collected",
             "makes the glass harder to melt down evenly",
             "matters less than the cost of hauling the glass"],
            0,
            ["Correct. The passage says mixing colors lowers the value of recycled glass.",
             "Uneven collection and mixed colors are given as two separate problems.",
             "The passage speaks of what the glass is worth to a bottle maker, not of how it melts.",
             "Both are given as problems, and the passage does not rank them."],
            "Mixed colors lower the recycled material's value, the passage states."),
        "structure": (
            "The author contrasts 'this ideal' with 'reality' mainly to",
            ["highlight the gap between what is possible and what actually happens",
             "suggest that bottles should be refilled instead of melted",
             "describe in detail the industrial process by which new glass is manufactured",
             "compare glass with plastic across several points of difference"],
            0,
            ["Correct. The contrast spotlights the gap the author wants fixed.",
             "Refilling is never mentioned; the passage wants more glass melted and used again.",
             "Manufacturing is not described.",
             "Plastic is not compared in detail."],
            "The ideal-versus-reality contrast frames the central problem."),
        "wic": (
            "As used in the passage, the word “lags” most nearly means",
            ["falls short", "wraps in insulation", "runs ahead", "grows tired"],
            0,
            ["Correct. Reality falls short of the ideal.",
             "A plumber lags a pipe by wrapping it, but nothing is being wrapped here.",
             "It falls behind, not ahead.",
             "A tired runner may lag, but here nothing is tired; reality comes up short of the ideal."],
            "Here 'lags' means falls short of or behind."),
        "evidence": (
            "Which detail best supports the claim that current systems limit glass recycling?",
            ["the statement that much glass ends up in landfills because collection is uneven",
             "the statement that a bottle recycled today can become a bottle next month",
             "the statement that glass can be melted down and remade again and again without losing quality",
             "the statement that our systems, not the material, need redesigning"],
            0,
            ["Correct. Uneven collection sending glass to landfills shows a system limitation.",
             "This describes the ideal, not the limit.",
             "Quality retention is a property of glass, not a system failure.",
             "This repeats the claim in other words; it offers no evidence for it."],
            "System limits are supported by the uneven-collection detail."),
    },
    {
        "id": "lighthouse", "title": "Keeping the Light",
        "text": (
            "For centuries a lighthouse meant a keeper. Someone had to climb the tower every evening, trim the "
            "wick, polish the lens, and wind the clockwork that turned the light, and then stay awake to see "
            "that it kept turning. Storms made the work dangerous and the isolation made it lonely; keepers on "
            "rock stations might go weeks without a supply boat. Ships depended on that faithful beam all the "
            "same. In the twentieth century automation arrived. Electric lamps, timers, and remote sensors took "
            "over the tasks one by one. When a bulb burned out, a machine swung a new one into its place. The "
            "keepers were withdrawn from most towers, and the lights shone on without them. But a keeper could "
            "notice a boat in trouble, or a fog coming in before the instruments did. An automatic lamp can only "
            "turn."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["Machines kept the lighthouses shining, but the watch that a keeper had kept was lost.",
             "Machines failed in the lighthouses because they could not do all the work of a keeper.",
             "Keepers left the lighthouses because the work had become too lonely and too dangerous.",
             "Most lighthouses still need a keeper to climb the tower and light the lamp."],
            0,
            ["Correct. The passage tells how machines took over the lamp and ends with what an automatic lamp cannot do.",
             "The lights 'shone on without them.' What was lost was a watcher, not the light.",
             "They were withdrawn when machines took over their tasks.",
             "Machines now do this work in most towers."],
            "The passage tells how machines took over the lamp and ends with what an automatic lamp cannot do."),
        "inference": (
            "It can reasonably be inferred that, before automation, a ship near the coast at night relied on",
            ["someone who stayed awake to tend the light.",
             "sensors that warned of fog.",
             "supply boats that brought news of the weather.",
             "keepers who spoke to it by radio."],
            0,
            ["Correct. Ships 'depended on that faithful beam,' and the beam depended on a keeper who saw that it kept turning.",
             "Sensors came later, with automation.",
             "The supply boats came to the keepers, sometimes weeks apart.",
             "The passage mentions the light and says nothing of a radio."],
            "Ships 'depended on that faithful beam,' and the beam depended on a keeper who saw that it kept turning."),
        "structure": (
            "Which choice best describes the overall structure of the passage?",
            ["It describes a job, tells how machines took it over, and then says what was lost.",
             "It describes a job, tells why few people wanted it, and then proposes a way to attract more.",
             "It describes a machine, tells how it works, and then compares it with a newer one.",
             "It describes one keeper's first night in a tower, then his last, and then his later life."],
            0,
            ["Correct. The keeper's tasks come first, then the lamps and sensors, and last the things that only a keeper could notice.",
             "The work is called lonely, but nobody is being asked to take it up.",
             "The passage begins with a person, not a machine.",
             "No single keeper is followed."],
            "The keeper's tasks come first, then the lamps and sensors, and last the things that only a keeper could notice."),
        "wic": (
            "As used in the passage, the word “faithful” most nearly means",
            ["dependable",
             "religious",
             "exactly copied",
             "full of trust"],
            0,
            ["Correct. Ships could count on the beam to be there every night.",
             "The faithful can be the members of a church, but this is a beam of light.",
             "A faithful copy matches its model. The beam is not a copy of anything.",
             "It was the ships that trusted the beam, not the beam that trusted them."],
            "Ships could count on the beam to be there every night."),
        "evidence": (
            "Which detail from the passage best supports the claim that a keeper did more than tend the light?",
            ["A keeper could notice a boat in trouble.",
             "Someone had to wind the clockwork that turned the light.",
             "Keepers might go weeks without a supply boat.",
             "A machine could swing a new bulb into place."],
            0,
            ["Correct. Watching for boats in trouble is a service that has nothing to do with the lamp.",
             "Winding the clockwork was part of tending the light.",
             "This shows how lonely the work was, not what else a keeper did.",
             "This is something that machines took over from the keeper."],
            "Watching for boats in trouble is a service that has nothing to do with the lamp."),
    },
    {
        "id": "seedbank", "title": "A Vault for Seeds",
        "text": (
            "Inside a frozen mountain on the Norwegian island of Spitsbergen, in the Arctic archipelago of "
            "Svalbard, a vault holds seeds. More than a million samples, sent by seed banks all over the world, "
            "rest there in sealed foil packets at temperatures far below freezing. The cold slows the seeds' "
            "aging to a crawl, so that even after decades they can still sprout. The vault is a backup. If a "
            "war, a flood, or a disease wipes out a collection somewhere, samples can be withdrawn and grown "
            "again. Its keepers hope it will rarely be needed, the way one hopes never to use a fire "
            "extinguisher. The first to need it were researchers who could no longer maintain their seed bank in "
            "Syria because of the war there. In 2015, and again in 2017, they asked for deposits back, and they "
            "planted them in Lebanon and Morocco. Later, some of the new seeds were sent back to the frozen "
            "vault."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["A frozen vault keeps spare seeds safe in case other collections are lost.",
             "A frozen vault holds the only seeds left of many crops that farmers no longer plant.",
             "A seed bank in Syria was moved to an island in Norway to escape a war.",
             "Seeds that have been frozen grow better than seeds that have not."],
            0,
            ["Correct. The passage calls the vault 'a backup' and gives one case, the seed bank in Syria, in which it was used as one.",
             "The seeds are copies sent by other seed banks, which keep collections of their own.",
             "The researchers from Syria took seeds out of the vault and planted them in two other countries.",
             "The cold keeps seeds able to sprout; nothing says that it improves them."],
            "The passage calls the vault 'a backup' and gives one case, the seed bank in Syria, in which it was used as one."),
        "inference": (
            "The comparison to a fire extinguisher mainly suggests that the vault",
            ["is worth having even if it is hardly ever used.",
             "must be tested often to be sure that it works.",
             "is there to protect the seeds from fire.",
             "can be used only once and must then be refilled."],
            0,
            ["Correct. People keep an extinguisher ready and hope not to need it, and the vault's keepers feel the same way.",
             "That is true of an extinguisher, but the passage compares only the hope of not needing it.",
             "War, flood, and disease are the dangers named, and they threaten other collections.",
             "Seeds were withdrawn twice, and nothing says that the vault was emptied."],
            "People keep an extinguisher ready and hope not to need it, and the vault's keepers feel the same way."),
        "structure": (
            "The passage develops its main idea mainly by",
            ["explaining what the vault is for and then telling of a time when it was needed.",
             "explaining how the vault was built and then telling what it cost.",
             "raising a doubt about whether the vault is needed and then giving an answer to it.",
             "comparing several seed vaults and then telling which is the best."],
            0,
            ["Correct. First come the seeds, the cold, and the idea of a backup, and then the researchers from Syria.",
             "Neither the building nor the cost is described.",
             "No doubt is raised; the passage explains and gives an example.",
             "Only one vault is described."],
            "First come the seeds, the cold, and the idea of a backup, and then the researchers from Syria."),
        "wic": (
            "As used in the passage, the word “crawl” most nearly means",
            ["a very slow pace",
             "a complete stop",
             "a way of swimming",
             "a move on hands and knees"],
            0,
            ["Correct. The seeds still age in the cold, but so slowly that they can sprout after decades.",
             "The aging is slowed, not ended; at a crawl, something still moves.",
             "The crawl is a swimming stroke, but the word is used here for the speed of aging.",
             "That is how a baby crawls. Here it is aging that goes at a crawl."],
            "The seeds still age in the cold, but so slowly that they can sprout after decades."),
        "evidence": (
            "Which detail from the passage best supports the claim that the cold keeps seeds alive?",
            ["Seeds kept there can still sprout after decades.",
             "The samples are sealed in packets made of foil.",
             "The samples come from seed banks all over the world.",
             "The vault is inside a mountain in the Arctic."],
            0,
            ["Correct. A seed that sprouts is alive, and these can do so after a very long time in the cold.",
             "This tells how the seeds are packed, not what the cold does.",
             "Where the seeds come from does not show that they are alive.",
             "This tells why it is cold there, not what the cold does to the seeds."],
            "A seed that sprouts is alive, and these can do so after a very long time in the cold."),
    },
]


# Paired passages for cross-text connections. Each: two short texts that share a
# topic but differ in stance, plus two cross-text questions.
PAIRED = [
    {
        "id": "homework",
        "text_a": ("Homework in the early grades teaches children to be responsible, and it helps them remember "
                   "the day's lessons. A short task every evening builds the habit of working alone, long before "
                   "much depends on it."),
        "text_b": ("For young children, homework does little to raise achievement, and it can sour them on "
                   "school. The time that goes into worksheets would be better spent reading for pleasure or "
                   "playing outside."),
        "questions": [
            (
             "How would the author of Text 2 most likely respond to the claim in Text 1 that homework helps young children 'remember the day's lessons'?",
             ["The gain is small, and it may turn children against school.",
              "The gain is real, but only when a parent helps with the work.",
              "The gain would be larger if the worksheets were longer.",
              "The gain comes later, when more depends on the work."],
             0,
             ["Correct. Text 2 says that homework 'does little to raise achievement' and 'can sour them on school.'",
              "Text 2 does not mention parents.",
              "Text 2 wants less time spent on worksheets, not more.",
              "It is Text 1 that looks ahead to later years. Text 2 speaks only of young children."],
             "Text 2 says that homework 'does little to raise achievement' and 'can sour them on school.'"),
            (
             "Which choice best describes the relationship between the two texts?",
             ["They agree that young children need homework but not on how much.",
              "Text 2 gives an example of the benefits described in Text 1.",
              "They reach opposite conclusions about homework for young children.",
              "Text 2 explains the cause of a problem that Text 1 describes."],
             2,
             ["Text 2 would give the time to other things altogether.",
              "Text 2 doubts those benefits.",
              "Correct. Text 1 recommends a short task every evening; Text 2 would spend that time on reading or play.",
              "Text 1 describes no problem; it recommends homework."],
             "Text 1 recommends a short task every evening; Text 2 would spend that time on reading or play."),
        ],
    },
    {
        "id": "zoos",
        "text_a": (
            "Nobody protects an animal that is only a word. At the zoo last week I watched a boy stand for twenty "
            "minutes in front of an okapi, an animal that he had not known existed. No film does that. Zoos pay for "
            "work in the wild, but their real work is done at the glass, one visitor at a time."),
        "text_b": (
            "I do not doubt that children love the zoo. I doubt that the okapi does. A good enclosure is still a "
            "small part of the ground that it would cover in its own forest. My students have never seen a blue "
            "whale except on a screen, and last spring they raised four hundred dollars to protect them. People can "
            "care about what they have not stood beside."),
        "questions": [
            ("Based on the texts, how does the author of Text 2 answer Text 1's claim that 'no film does that'?",
             ["With an example of students who helped an animal that they had seen only on a screen",
              "With evidence that films about wild animals reach far more people every year than zoos do",
              "With the argument that the boy would have learned more about the okapi from a film",
              "With the admission that only a living animal can make people care about its kind"],
             0,
             ["Correct. The students raised four hundred dollars for whales that they knew only from a screen.",
              "The author gives no numbers of viewers or of visitors.",
              "What the boy learned is not discussed; the author's doubt is about the okapi's own life.",
              "The last sentence of Text 2 says the opposite."],
             "Text 1 says that people must meet an animal to care about it. The students and the whales are a case "
             "where they did not."),
            ("The two authors would most likely disagree about whether",
             ["children enjoy looking at the animals in a zoo.",
              "people have to see an animal in person before they will protect it.",
              "zoos give money to protect animals in the wild.",
              "an enclosure gives an animal a good deal less room than it would have in the wild."],
             1,
             ["Text 1 describes a boy who was fascinated, and Text 2 does 'not doubt that children love the zoo.'",
              "Correct. Text 1 says that nobody protects an animal that is 'only a word'; Text 2 says that people "
              "can care about what they 'have not stood beside.'",
              "Text 1 says that they do, and Text 2 does not deny it.",
              "Text 2 says so, and Text 1 does not deny it."],
             "Look for a point on which each text takes a side. Three of the four are raised by one author and left "
             "alone by the other, or shared."),
        ],
    },
    {
        "id": "screens",
        "text_a": ("A student with a tablet carries a whole library, can search a book in a second, and can make "
                   "the print as large as she likes. For many readers, screens have made reading easier."),
        "text_b": ("When researchers compare the two, people tend to understand a text a little better on paper "
                   "than on a screen. Perhaps paper slows us down and holds our attention. Schools should keep "
                   "printed books at the center of the classroom."),
        "questions": [
            (
             "Based on the texts, the two authors would most likely disagree about whether",
             ["reading on a screen serves students as well as reading on paper does.",
              "the print on a screen can be made larger.",
              "a tablet can hold a great many books.",
              "schools should ask students to read whole books and not only parts of them."],
             0,
             ["Correct. Text 1 says that screens have made reading easier; Text 2 says that readers understand more on paper.",
              "Text 1 says so, and nothing in Text 2 denies it.",
              "Text 2 does not question what a tablet can hold.",
              "Neither author discusses how much students should read."],
             "Text 1 says that screens have made reading easier; Text 2 says that readers understand more on paper."),
            (
             "How would the author of Text 2 most likely respond to the advantages of screens listed in Text 1?",
             ["They are real, but they will matter less as printed books get cheaper.",
              "They help readers with long books but not with short ones.",
              "They are real, but understanding matters more than convenience.",
              "They are the reason that students read more than they used to."],
             2,
             ["Text 2 does not mention what books cost.",
              "Text 2 makes no difference between long and short texts.",
              "Correct. Text 2 denies none of them. It argues from what readers understand.",
              "Neither text says that students read more now."],
             "Text 2 denies none of them. It argues from what readers understand."),
        ],
    },
    {
        "id": "remote",
        "text_a": ("Working from home saves people a long commute, spares them the noise of an office, and lets "
                   "them live where they like. In one large survey, most said that it helped them get their work "
                   "done."),
        "text_b": ("When home is also the office, the workday never quite ends. And good ideas often start with "
                   "a chat in the hallway that nobody planned. Some work goes better when people are in the same "
                   "room."),
        "questions": [
            (
             "Based on the texts, how do the authors differ in their overall view of working from home?",
             ["Text 1 stresses what workers gain from it, and Text 2 stresses what is lost.",
              "Text 1 stresses what is wrong with it, and Text 2 defends it.",
              "Text 1 thinks that everyone should do it, and Text 2 thinks that no one should.",
              "Text 1 looks at what it costs a company, and Text 2 looks at what it saves."],
             0,
             ["Correct. Text 1 lists a shorter day on the road, quiet, and choice; Text 2 lists a workday without an end and missed conversations.",
              "This turns the two views around.",
              "Neither goes so far. Text 2 says only that 'some work' goes better in person.",
              "Neither text discusses a company's costs."],
             "Text 1 lists a shorter day on the road, quiet, and choice; Text 2 lists a workday without an end and missed conversations."),
            (
             "The author of Text 2 would most likely say that Text 1 overlooks",
             ["the noise that people put up with in an office.",
              "the time that people spend on the road.",
              "the ideas that come out of chance conversations.",
              "what workers themselves say about it."],
             2,
             ["Text 1 names this noise as something that workers are spared.",
              "The commute is the first thing that Text 1 mentions.",
              "Correct. Text 2 values 'a chat in the hallway that nobody planned,' and Text 1 says nothing of it.",
              "Text 1 reports what workers said in a survey."],
             "Text 2 values 'a chat in the hallway that nobody planned,' and Text 1 says nothing of it."),
        ],
    },
    {
        "id": "wolves",
        "text_a": ("Reintroducing wolves to a national park restored its balance: with deer no longer "
                   "overgrazing, young trees returned, and with them came birds and beavers. A single "
                   "predator revived a whole landscape."),
        "text_b": ("Crediting wolves alone for the park's recovery oversimplifies a messy story. Weather, "
                   "other species, and human management all shifted at once, which makes the wolves' exact "
                   "role hard to isolate."),
        "questions": [
            ("Based on the texts, the author of Text 2 would most likely characterize the claim in Text 1 as",
             ["overstated, because several other factors also contributed to the recovery",
              "right about the trees but wrong about the birds and beavers",
              "invented, because the young trees never came back",
              "outdated, because the wolves have since left the park"],
             0,
             ["Correct. Text 2 says crediting wolves alone oversimplifies a multi-cause story.",
              "Text 2 does not single out any one part of the recovery.",
              "Text 2 accepts that the park recovered; it asks what brought the recovery about.",
              "Nothing says that the wolves have left."],
             "Text 2 sees Text 1's single-cause claim as overstated."),
            ("Which choice best describes how Text 2 relates to Text 1?",
             ["It complicates the explanation in Text 1 by adding several other causes.",
              "It supports the explanation in Text 1 with results from other parks.",
              "It accepts the explanation in Text 1 but says that the recovery cost too much.",
              "It replaces the explanation in Text 1 with a better one, a change in the weather."],
             0,
             ["Correct. Text 2 introduces additional factors that complicate the single-cause story.",
              "No other park is mentioned.",
              "The cost of the recovery is not mentioned.",
              "The weather is one of several causes named, and none is said to be the whole answer."],
             "Text 2 complicates Text 1 by adding multiple causes."),
        ],
    },
    {
        "id": "cursive",
        "text_a": ("Teaching cursive trains the hand, lets students read letters written long ago, and gives "
                   "each of them a script of their own. A school that drops it cuts a link to the past."),
        "text_b": ("There are only so many hours in a school week. Better to spend them on typing and clear "
                   "printing, which students will use every day. Cursive is charming, and anyone who likes it "
                   "can learn it at home."),
        "questions": [
            (
             "Based on the texts, the two authors most clearly disagree about whether",
             ["schools should spend class time on cursive.",
              "some old letters were written in cursive.",
              "students need to learn to write by hand at all.",
              "typing is a useful thing to know."],
             0,
             ["Correct. Text 1 warns schools not to drop it. Text 2 would give the hours to typing and printing.",
              "Text 1 says so, and nothing in Text 2 denies it.",
              "Text 2 wants students to learn 'clear printing,' which is writing by hand.",
              "Text 2 calls it useful, and Text 1 does not say otherwise."],
             "Text 1 warns schools not to drop it. Text 2 would give the hours to typing and printing."),
            (
             "How would the author of Text 2 most likely respond to the warning in Text 1 about 'a link to the past'?",
             ["The link will be lost however many hours a school gives to cursive.",
              "The link is already kept alive by typing, which is by now an old skill as well.",
              "The link may be worth something, but everyday skills deserve the time more.",
              "The link matters only to students who have trouble with printing."],
             2,
             ["Text 2 does not say what will happen to cursive; it says how to use the hours.",
              "Text 2 praises typing because students will use it, not because it is old.",
              "Correct. Text 2 calls cursive 'charming' and leaves it to those who like it. What it wants from the school week is everyday skills.",
              "Text 2 does not connect cursive with students who have trouble."],
             "Text 2 calls cursive 'charming' and leaves it to those who like it. What it wants from the school week is everyday skills."),
        ],
    },
    {
        "id": "tourism",
        "text_a": (
            "Our town had lost its cannery and half its stores before the visitors came. Now they fill the "
            "restaurants, hire the fishing guides, and spend enough in three months to keep five shops open all "
            "year. A small town that can draw visitors should draw as many as it can."),
        "text_b": (
            "Visitors saved my town too, for about ten years. Then the rents went up, and the cooks and shop clerks "
            "could no longer afford to live where they worked. The quiet harbor that people had come to see was a "
            "line of buses. I would still welcome visitors. I would decide first how many."),
        "questions": [
            ("Based on the texts, how would the author of Text 2 most likely respond to Text 1's claim that a town "
             "should draw 'as many as it can'?",
             ["By saying that too many visitors can harm the people who live and work in a town",
              "By saying that visitors spend too little in a small town to keep its shops open",
              "By saying that a small town does better when it keeps visitors away altogether",
              "By saying that a town needs even more visitors once its rents have begun to rise"],
             0,
             ["Correct. Text 2 describes higher rents, workers who had to move away, and a harbor full of buses.",
              "The author says that visitors saved the town at first, so their money mattered.",
              "The author 'would still welcome visitors.' The question is how many.",
              "Rising rents are part of the harm that the visitors did."],
             "Both towns were helped by visitors. The author of Text 2 has seen what happened when nobody set a "
             "limit."),
            ("On which point would the two authors most likely agree?",
             ["A town should decide how many visitors it can take.",
              "Visitors make a town too expensive for those who work in it.",
              "The more visitors a town can draw, the better off it is.",
              "Visitors can bring a struggling town back to life."],
             3,
             ["Only Text 2 asks for a limit; Text 1 wants as many visitors as possible.",
              "Only Text 2 reports this. Text 1 speaks of shops that stay open and of guides who are hired.",
              "This is the view of Text 1, and Text 2 was written to question it.",
              "Correct. Text 1 describes shops that stayed open, and Text 2 says that visitors 'saved my town too.'"],
             "The word 'too' in the first sentence of Text 2 grants what Text 1 has just described."),
        ],
    },
    {
        "id": "grades",
        "text_a": ("Letter grades give students a clear target. They also tell a college or an employer, at a "
                   "glance, how a student has done. Nothing else does both jobs so simply."),
        "text_b": ("Grades push students to chase points when they should be trying to understand. And one "
                   "letter hides a good deal: two students with a B may have learned quite different things. "
                   "Detailed comments would tell both of them more."),
        "questions": [
            (
             "Based on the texts, the two authors most clearly disagree about whether",
             ["a letter grade is a good way to report what a student has learned.",
              "students should be told how well they are doing.",
              "colleges pay attention to the grades that students get.",
              "comments on a student's work take a teacher more time than a letter does."],
             0,
             ["Correct. Text 1 likes the clear, simple letter; Text 2 says that the letter hides too much.",
              "Both want this, one by a letter and the other by comments.",
              "Text 1 says that grades inform colleges, and Text 2 does not deny it.",
              "Neither text mentions a teacher's time."],
             "Text 1 likes the clear, simple letter; Text 2 says that the letter hides too much."),
            (
             "Which choice best states how Text 2 challenges Text 1?",
             ["It argues that students would work harder if there were more grades.",
              "It argues that colleges and employers no longer look at grades.",
              "It argues that a grade is simple only because it leaves so much out.",
              "It argues that students should not be judged on their work at all."],
             2,
             ["Text 2 says that grades push students in the wrong direction.",
              "Text 2 says nothing about what colleges and employers do.",
              "Correct. Text 1 praises a letter that can be read 'at a glance.' Text 2 answers that one letter 'hides a good deal.'",
              "Text 2 wants detailed comments, which are also a judgment of the work."],
             "Text 1 praises a letter that can be read 'at a glance.' Text 2 answers that one letter 'hides a good deal.'"),
        ],
    },
]


def _shuffle(rng, options, correct_index, rationales):
    order = list(range(len(options)))
    rng.shuffle(order)
    new_options = [options[i] for i in order]
    new_rats = [rationales[i] for i in order]
    return new_options, order.index(correct_index), new_rats


def _reading_q(passage, skill, qtype, est, rng):
    prompt, options, ci, rats, expl = passage[skill]
    options, ci, rats = _shuffle(rng, options, ci, rats)
    stim = {"type": "passage", "title": passage["title"], "text": passage["text"]}
    skill_tag = {"main_idea": "main-idea", "inference": "inference",
                 "structure": "structure", "wic": "vocabulary",
                 "evidence": "evidence"}[skill]
    sub = {"main_idea": "central_idea", "inference": "implied_meaning",
           "structure": "overall_structure", "wic": "vocabulary",
           "evidence": "textual_evidence"}[skill]
    return mc(prompt, options, ci, rats, subskill=sub, qtype=qtype,
              explanation=expl, tags=["reading", skill_tag], est=est, stimulus=stim)


def _passage_complexity(p) -> float:
    """A rough reading-difficulty proxy from prose density: longer passages with
    longer sentences and words read harder. Used to order tiers so easy -> hard
    actually trends harder instead of following authoring order."""
    text = p["text"]
    words = text.split()
    sents = [s for s in text.replace("!", ".").replace("?", ".").split(".") if s.strip()]
    avg_word = sum(len(w) for w in words) / max(1, len(words))
    avg_sent = sum(len(s.split()) for s in sents) / max(1, len(sents))
    return len(text) + 12 * avg_sent + 40 * avg_word


def build_reading(skill: str, rng: random.Random):
    """Return one question body per passage for the given reading skill key,
    ordered hardest-first. The generator pops from the end per tier (easy first),
    so the simplest passages land in the easy tier and the densest in hard."""
    qtype = "passage_reading"
    est = 80 if skill in ("evidence", "structure") else 70
    ordered = sorted(PASSAGES, key=_passage_complexity, reverse=True)
    return [_reading_q(p, skill, qtype, est, rng) for p in ordered]


def split_reading(items, per_lesson):
    """Share one skill's passage questions between its three lessons and its bank.

    ``items`` come from ``build_reading`` (hardest first). The passages are cut
    into three equal bands by reading difficulty. Each lesson takes
    ``per_lesson`` questions spread evenly across its own band, and the rest of
    the band goes to that tier's practice bank, so every authored passage is
    used and the hard lesson draws on the densest third.

    Returns ``(stack, bank)``: ``stack`` is popped from the end by the lesson
    builder (easy lesson first); ``bank`` maps a tier index to its extra items.
    """
    ordered = items[::-1]                       # easiest first
    size = len(ordered) // 3
    bands = [ordered[:size], ordered[size:2 * size], ordered[2 * size:]]
    lessons, bank = [], {}
    for tier, (band, take) in enumerate(zip(bands, per_lesson)):
        take = min(take, len(band))
        picked = {round(i * (len(band) - 1) / max(1, take - 1)) for i in range(take)} if take > 1 else {0}
        k = 0
        while len(picked) < take:               # rounding collisions on a short band
            picked.add(k)
            k += 1
        lessons += [band[i] for i in sorted(picked)]
        bank[tier] = [band[i] for i in range(len(band)) if i not in picked]
    return lessons[::-1], bank


def _pair_complexity(pair) -> float:
    """Combined prose density of both texts in a pair (see _passage_complexity)."""
    return (_passage_complexity({"text": pair["text_a"]})
            + _passage_complexity({"text": pair["text_b"]}))


def build_cross_text(rng: random.Random):
    """Return all cross-text question bodies from paired passages, ordered
    hardest-first so the generator's end-popping puts the simplest pairs in the
    easy tier and the densest in hard (matching build_reading)."""
    items = []
    for pair in sorted(PAIRED, key=_pair_complexity, reverse=True):
        stim = {"type": "paired_passages", "title": "Paired passages",
                "text": pair["text_a"], "text_b": pair["text_b"]}
        for prompt, options, ci, rats, expl in pair["questions"]:
            options, ci, rats = _shuffle(rng, options, ci, rats)
            items.append(mc(prompt, options, ci, rats,
                            subskill="compare_viewpoints", qtype="passage_reading",
                            explanation=expl, tags=["reading", "cross-text"],
                            est=90, stimulus=stim))
    return items


# Additional original passages (kept separate for independent expansion).
from .passages_extra import PASSAGES2, PAIRED2  # noqa: E402
PASSAGES.extend(PASSAGES2)
PAIRED.extend(PAIRED2)
from .passages_more import PASSAGES3, PAIRED3  # noqa: E402
PASSAGES.extend(PASSAGES3)

from .passages_new import PASSAGES4  # noqa: E402
PASSAGES.extend(PASSAGES4)
PAIRED.extend(PAIRED3)
