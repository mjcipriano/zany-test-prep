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
             "No rinsing is described.",
             "Nothing is being discarded.",
             "An octopus does not feel embarrassment; the sense here is about color."],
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
            ["moved slowly", "complained quietly", "crawled on hands and knees", "frightened people"],
            0,
            ["Correct. Ideas moved slowly from city to city before the press.",
             "No complaining is meant.",
             "Ideas do not literally crawl; the sense is slow movement.",
             "Nothing about fear is implied."],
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
            "The tardigrade is smaller than a grain of salt and looks faintly comical, a plump tube plodding "
            "along on eight stubby legs. It lives in the film of water on moss, and moss dries out. When that "
            "happens the animal pulls in its legs, expels nearly all of its water, and curls into a husk "
            "called a tun. A tun does not eat or move, and by most measures it is not doing anything at all. "
            "It can also be boiled, frozen, exposed to the vacuum of space, and hit with doses of radiation "
            "that would kill nearly any other animal. Years later, a single drop of water can revive it. How "
            "the cells survive being dried is still being worked out. One clue is a set of proteins, found "
            "only in tardigrades, that seem to harden into a kind of glass as the water leaves, cradling the "
            "delicate structures inside each cell until it returns."),
        "main_idea": (
            "Which choice best states the main idea of the passage?",
            ["The tardigrade endures extreme conditions by drying into a protected, revivable state.",
             "The tardigrade is the smallest animal that scientists have ever discovered anywhere on Earth.",
             "Scientists have now fully explained exactly how the tardigrade protects its cells.",
             "The tardigrade can survive only in the vacuum and radiation of outer space."],
            0,
            ["Correct. The passage centers on how the tardigrade endures extremes by drying out.",
             "The passage compares its size to salt but never calls it the smallest animal.",
             "The text says scientists are 'still untangling' the mechanism.",
             "Space is one extreme it can survive, not its home."],
            "The passage's focus is the dehydration survival strategy and its partial explanation."),
        "inference": (
            "It can reasonably be inferred that the 'tun' state is best described as a form of",
            ["suspended dormancy from which the animal can later revive",
             "rapid growth that lets the animal enlarge under stress",
             "permanent death that ends the animal's life for good",
             "social cooperation among many tardigrades at once"],
            0,
            ["Correct. The animal halts activity yet can revive, indicating dormancy.",
             "Drying into a husk is not growth.",
             "It can be revived, so it is not dead.",
             "No social behavior is described."],
            "Because the creature can be revived after years, the tun is a dormant, not lethal, state."),
        "structure": (
            "The passage is organized mainly by",
            ["introducing the animal, then its survival ability, then a proposed mechanism",
             "comparing the tardigrade in detail with a single named rival animal",
             "tracing the history of tardigrade research decade by decade in chronological order",
             "presenting and defending an argument for funding human space travel"],
            0,
            ["Correct. It moves from description to ability to a tentative explanation.",
             "No specific competitor is named.",
             "No decade-by-decade history is given.",
             "The passage does not argue for funding."],
            "The structure proceeds from portrait to capability to mechanism."),
        "wic": (
            "As used in the passage, the word “cradling” most nearly means",
            ["protectively holding", "rocking to sleep", "complaining about", "measuring carefully"],
            0,
            ["Correct. The proteins shield delicate structures.",
             "No literal rocking occurs.",
             "Nothing is being complained about.",
             "Measuring is not the sense here."],
            "The proteins 'cradle' structures in the sense of protectively holding them."),
        "evidence": (
            "Which detail best supports the claim that the tardigrade can revive after a long delay?",
            ["the statement that years later a single drop of water can revive the creature",
             "the statement that the comical-looking animal plods along on eight stubby legs",
             "the statement that the tardigrade is smaller than a single grain of salt",
             "the statement that it expels most of its water as it dries into a husk"],
            0,
            ["Correct. 'Years later' directly establishes the long delay before revival.",
             "Its legs are unrelated to revival timing.",
             "Its size does not address the delay.",
             "Expelling water describes entering the tun, not the delay before revival."],
            "The long-delay claim rests on the 'years later' detail."),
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
            "Which choice best captures the main idea of the passage?",
            ["A fine instrument reveals the skill Nadia had built through her earlier struggle.",
             "Nadia decides to give up the violin entirely once the recital has ended.",
             "Battered school instruments teach a student more than fine instruments ever could.",
             "Nadia's teacher refuses to let her borrow the fine loaner violin at all."],
            0,
            ["Correct. The closing lines tie the fine violin to the skill she had quietly built.",
             "She does not quit; she gains insight.",
             "The passage shows the loaner as finer than her battered school violin.",
             "The teacher hands her the loaner rather than refusing."],
            "The narrative resolves on the idea that her growth, not just the violin, produced the beautiful playing."),
        "inference": (
            "It can reasonably be inferred that Nadia almost refused the loaner because she",
            ["felt unworthy of playing such a fine and valuable instrument",
             "strongly disliked the pieces she was assigned for the recital",
             "actually preferred instruments whose tuning pegs kept slipping",
             "had never learned how to read the music set before her"],
            0,
            ["Correct. 'It felt wrong to play something so fine' signals a sense of unworthiness.",
             "Her feelings about the pieces are not the reason given.",
             "She struggled with slipping pegs; she did not prefer them.",
             "Nothing suggests she cannot read music."],
            "Her hesitation stems from feeling the instrument was too fine for her."),
        "structure": (
            "The passage is structured as",
            ["a moment of doubt that gradually gives way to a realization",
             "a numbered list of tips for choosing a good violin",
             "a back-and-forth debate between two rival musicians about technique",
             "a chronological history of one town's orchestra"],
            0,
            ["Correct. It moves from Nadia's hesitation to her concluding insight.",
             "No tips are offered.",
             "There is no debate between characters.",
             "It is a single scene, not an orchestra's history."],
            "The arc runs from doubt to epiphany."),
        "wic": (
            "As used in the passage, the word “drew” most nearly means",
            ["pulled", "sketched", "attracted a crowd", "concluded"],
            0,
            ["Correct. She pulled the bow across the strings.",
             "No drawing or sketching is involved.",
             "No crowd is attracted in that sentence.",
             "It does not mean 'concluded' here."],
            "To 'draw the bow' means to pull it across the strings."),
        "evidence": (
            "Which detail best supports the idea that Nadia's playing improved on the loaner?",
            ["the detail that notes she had fought for all year now arrived easily",
             "the detail that two of her school violin's pegs slipped every lesson",
             "the detail that she returned the borrowed violin to its case afterward",
             "the detail that she had nearly refused the instrument to begin with"],
            0,
            ["Correct. The ease of once-difficult notes shows improved playing.",
             "Slipping pegs describe the old instrument, not improvement.",
             "Returning the violin does not show improved playing.",
             "Her near-refusal is about hesitation, not improvement."],
            "Improvement is shown by once-hard notes arriving easily."),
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
             "No floating is meant.",
             "No snow-like piling is meant.",
             "It has nothing to do with sleep."],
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
             "Transparency is not the sense here.",
             "No profit is meant.",
             "No leaping is meant."],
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
            "Which choice best states the central idea of the passage?",
            ["Volcanic ash builds fertile soil, drawing farmers despite the danger of eruptions.",
             "Volcanoes pose essentially no danger to the farms and villages that sit on their slopes.",
             "Farming is effectively impossible anywhere within reach of a volcano.",
             "Potassium is the single mineral that crops need in order to grow well."],
            0,
            ["Correct. The passage explains the fertility-versus-danger trade-off that keeps farmers near volcanoes.",
             "The passage notes a real danger, so volcanoes are not harmless.",
             "The passage says many people do farm there.",
             "It names potassium and phosphorus, not a single required mineral."],
            "The passage balances the benefit of fertile soil against eruption risk."),
        "inference": (
            "It can reasonably be inferred that farmers near volcanoes",
            ["accept a known risk in exchange for unusually productive land",
             "have no idea that the nearby volcano could ever erupt at all",
             "manage to harvest crops only in the years without any eruption",
             "would actually rather farm poor soil than the rich volcanic soil"],
            0,
            ["Correct. The passage describes weighing the gift of soil against the danger.",
             "They 'weigh' the danger, so they are aware of it.",
             "No such yearly pattern is stated.",
             "They value the rich soil, not poor soil."],
            "The 'uneasy bargain' framing implies an accepted, known risk."),
        "structure": (
            "The phrase 'the bargain is uneasy' marks a shift from",
            ["describing a clear benefit to acknowledging a real danger",
             "telling a personal story to listing a set of farming instructions",
             "praising the region's farmers to sharply criticizing them",
             "discussing volcanic ash to discussing the distant oceans"],
            0,
            ["Correct. The passage pivots from fertile-soil benefits to the danger overhead.",
             "No instructions follow.",
             "The passage does not criticize farmers.",
             "Oceans are never discussed."],
            "The phrase signals the turn from benefit to risk."),
        "wic": (
            "As used in the passage, the word “scatters” most nearly means",
            ["spreads widely", "frightens away", "destroys completely", "collects together"],
            0,
            ["Correct. The eruption spreads ash widely.",
             "Nothing is being frightened.",
             "It spreads ash, not destroys it.",
             "Scattering is the opposite of collecting."],
            "To 'scatter ash' is to spread it over a wide area."),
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
            "while seated. People mocked it, the rutted roads of the day made it impractical, and within a "
            "few years it had faded. Decades passed before inventors added pedals, at first fixed directly to "
            "the front wheel, then a chain that drove the rear one, then air-filled tires that smoothed the "
            "ride. Each change drew new riders, and by the 1890s the bicycle had become a craze. It offered "
            "something rare for the time: cheap, independent travel that needed no horse and no rails. For "
            "many people, and particularly for women, who had seldom been able to go anywhere alone, the "
            "machine widened the boundaries of daily life."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["The bicycle evolved through gradual improvements into a popular means of free travel.",
             "The very first bicycle was an immediate and widely celebrated success with the public.",
             "Early bicycles still depended on a horse in order to move from place to place.",
             "Working foot pedals were a built-in part of the very first bicycle design."],
            0,
            ["Correct. The passage traces stepwise improvements leading to the bicycle's popularity and freedom of movement.",
             "The first version was mocked and faded, not an immediate success.",
             "The passage says it needed no horse.",
             "The earliest version had no pedals."],
            "The passage's arc is incremental improvement culminating in widespread, independent travel."),
        "inference": (
            "It can reasonably be inferred that the bicycle's popularity in the 1890s depended on",
            ["earlier technical improvements such as pedals, a chain, and air-filled tires",
             "the complete disappearance of nearly every rutted road across the countryside",
             "a broad return to horse-drawn travel after a brief period of decline",
             "the original 1817 design being kept almost entirely unchanged"],
            0,
            ["Correct. The passage links each improvement to new riders before the craze.",
             "Roads did not disappear; rough roads were a problem.",
             "The bicycle's appeal was needing no horse.",
             "The design changed substantially from 1817."],
            "Popularity followed the accumulation of improvements."),
        "structure": (
            "The passage is organized mainly as",
            ["a chronological account of how one invention developed over time",
             "a side-by-side comparison of two competing rival inventors",
             "a set of numbered instructions for building a bicycle at home",
             "an argument warning readers against modern forms of transportation"],
            0,
            ["Correct. It proceeds from 1817 through later improvements to the 1890s.",
             "No two inventors are compared.",
             "No build instructions are given.",
             "It does not argue against transportation."],
            "The structure is a chronological development story."),
        "wic": (
            "As used in the passage, the word “widened” most nearly means",
            ["expanded", "measured", "flattened", "delayed"],
            0,
            ["Correct. The bicycle expanded the boundaries of daily life.",
             "No measuring is meant.",
             "Flattening is not the sense here.",
             "It does not mean to delay."],
            "To 'widen the boundaries' is to expand them."),
        "evidence": (
            "Which detail best supports the idea that the bicycle offered unusual freedom of movement?",
            ["the statement that it offered cheap, independent travel needing no horse and no rails",
             "the statement that the earliest version, built in 1817, was a wooden frame on two wheels",
             "the statement that people mocked the very earliest version of the machine",
             "the statement that rutted roads made the first version quite impractical"],
            0,
            ["Correct. Independent travel without horse or rails directly shows the freedom it offered.",
             "Its construction date does not address freedom.",
             "Mockery concerns the early version's reception.",
             "Poor roads describe an obstacle, not the freedom."],
            "Freedom of movement is supported by the 'no horse and no rails' detail."),
    },
    {
        "id": "microplastic", "title": "Small Pieces, Wide Reach",
        "text": (
            "Plastic does not go away; it gets smaller. Sunlight makes a bottle or a bag brittle, waves knock "
            "it about, and it breaks into fragments, and the fragments into smaller ones, until the pieces "
            "are too tiny to see. These microplastics have turned up in river water, in Arctic ice, and in "
            "the bodies of fish and birds. They have been found in table salt and in human blood. Because the "
            "particles are so small and so widely spread, filtering them out of the ocean is nearly "
            "impossible. What they do to a body is another matter. Researchers caution that the effects on "
            "health are not yet clear, and they warn against easy conclusions in either direction. The "
            "practical point does not depend on settling that. Once a bag has had time to shatter into pieces "
            "no net can catch, nothing can be done about it, so the cheapest fix is also the simplest one: "
            "keep the plastic out of the environment in the first place."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Plastic breaks into tiny, far-spread particles that resist removal, so prevention is best.",
             "Microplastics can be filtered out of the open ocean cheaply and quite easily.",
             "Scientists have firmly proven that microplastics pose no danger whatsoever to human health.",
             "Plastic disappears completely and harmlessly once sunlight has acted on it."],
            0,
            ["Correct. The passage describes the spread and persistence of microplastics and favors prevention.",
             "The passage says filtering is nearly impossible.",
             "It says health effects are not yet clear.",
             "It says plastic fragments rather than vanishes."],
            "The passage links persistence and spread to a prevention-first conclusion."),
        "inference": (
            "The passage most strongly implies that, regarding health effects, scientists are",
            ["cautious, because the available evidence is still incomplete",
             "certain that microplastics carry no health risk whatsoever",
             "certain that the health risk is already proven to be severe and lasting",
             "largely uninterested in studying the question at all"],
            0,
            ["Correct. They 'caution' that effects are 'not yet clear.'",
             "They do not claim there is no risk.",
             "They warn against easy conclusions, severe or not.",
             "Their cautions show interest, not indifference."],
            "The hedged language signals careful uncertainty."),
        "structure": (
            "The final sentence functions mainly to",
            ["present the author's recommended response to the problem",
             "introduce a brand-new scientific study and its findings",
             "define the term microplastic for the first time in the text",
             "describe the long history of how plastic is manufactured"],
            0,
            ["Correct. It offers prevention as the best fix.",
             "No new study is introduced there.",
             "The term is used earlier, not defined at the end.",
             "Manufacturing history is not discussed."],
            "The closing sentence delivers the recommendation."),
        "wic": (
            "As used in the passage, the word “shatter” most nearly means",
            ["break apart", "shine brightly", "freeze solid", "expand"],
            0,
            ["Correct. Plastic breaks apart into tiny pieces.",
             "No shining is meant.",
             "Freezing is unrelated.",
             "It breaks down, not expands."],
            "Here 'shatter into pieces' means to break apart."),
        "evidence": (
            "Which detail best supports the claim that microplastics are widespread?",
            ["the statement that they have turned up in river water, Arctic ice, and the bodies of animals",
             "the statement that the cheapest fix is to keep plastic out of the environment in the first place",
             "the statement that the full health effects of the particles are not yet clear",
             "the statement that plastic breaks down under steady sunlight and waves"],
            0,
            ["Correct. The list of far-flung locations directly shows how widespread they are.",
             "The 'fix' detail concerns response, not spread.",
             "Uncertain health effects do not address spread.",
             "Breakdown explains origin, not the geographic reach."],
            "Their spread is supported by the list of places they appear."),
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
             "Nothing suggests carelessness.",
             "The aim is the opposite of modest.",
             "No dishonesty is implied."],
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
             "No literal locking occurs.",
             "The information is conveyed, not hidden forever.",
             "Nothing is translated aloud."],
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
             "To grow tired is closer to 'flags'; here reality comes up short of the ideal."],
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
            "For centuries a lighthouse meant a keeper. Someone had to climb the tower every evening, trim "
            "the wick, polish the lens, and wind the clockwork that turned the light, and then stay awake to "
            "see that it kept turning. Storms made the work dangerous and the isolation made it lonely; "
            "keepers on rock stations might go weeks without a supply boat. Ships depended on that faithful "
            "beam all the same. In the twentieth century automation arrived. Electric lamps, timers, and "
            "remote sensors took over the tasks one by one, and the keepers were gradually withdrawn. The lights still shine, more reliably than ever. "
            "Nobody, though, is looking out from them now. A keeper could notice a boat in trouble, or a fog "
            "coming in before the instruments did, and an automatic lamp can only turn."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["Automation made lighthouses more reliable but ended the human role of the keeper.",
             "Lighthouses stopped working and went dark once automation was introduced.",
             "Lighthouse keepers were never really necessary for the lights to function properly.",
             "Modern lighthouses still need a keeper to climb the tower every night."],
            0,
            ["Correct. The passage contrasts improved reliability with the loss of the human keeper.",
             "The lights 'still shine,' more reliably than before.",
             "Keepers performed essential tasks for centuries.",
             "Automation withdrew the keepers."],
            "The passage balances technical gain against a human loss."),
        "inference": (
            "It can reasonably be inferred that, before automation, a lighthouse's reliability depended on",
            ["the constant nightly labor of a dedicated human keeper",
             "the complete absence of storms along that stretch of coast",
             "electric lamps, timers, and remote sensors doing the work",
             "the sheer height of the tower above the surrounding water"],
            0,
            ["Correct. Keepers performed the nightly tasks that kept the light burning.",
             "Storms occurred and made the work dangerous.",
             "Timers and sensors came later, with automation.",
             "Height alone did not keep the light lit."],
            "Reliability rested on the keeper's constant labor."),
        "structure": (
            "The passage is organized mainly as a shift from",
            ["a human-run past to an automated present",
             "a list of the world's most famous lighthouses",
             "a back-and-forth debate between two keepers",
             "a set of instructions for building a tower"],
            0,
            ["Correct. It moves from the era of keepers to the era of automation.",
             "No locations are listed.",
             "There is no debate between characters.",
             "No building instructions appear."],
            "The structure contrasts a manual past with an automated present."),
        "wic": (
            "As used in the passage, the word “faithful” most nearly means",
            ["dependable", "religious", "exactly accurate", "full of faith in others"],
            0,
            ["Correct. The beam was dependable for ships.",
             "No religious sense is intended.",
             "It is not about precise copying.",
             "The beam does not have faith."],
            "A 'faithful beam' is a dependable one."),
        "evidence": (
            "Which detail best supports the claim that automation improved reliability?",
            ["the statement that the lights still shine, more reliably than ever before",
             "the statement that storms made the keeper's nightly work on the tower dangerous",
             "the statement that the keepers were gradually withdrawn over time",
             "the statement that isolation made the work of the keeper lonely"],
            0,
            ["Correct. 'More reliably than ever' directly supports improved reliability.",
             "Dangerous storms concern the old hardship, not reliability gains.",
             "Withdrawal of keepers is the human cost, not the reliability claim.",
             "Loneliness describes the old role, not reliability."],
            "Improved reliability is stated directly in that detail."),
    },
    {
        "id": "seedbank", "title": "A Vault for Seeds",
        "text": (
            "Inside a frozen mountain on the Norwegian island of Spitsbergen, in the Arctic archipelago of Svalbard, a vault holds seeds. Hundreds of thousands of varieties of crops, sent by "
            "countries all over the world, rest there in sealed foil packets at temperatures far below "
            "freezing. The cold slows the seeds' aging to a crawl, so that even after decades they can still "
            "sprout. The vault is a backup. If a war, a flood, or a disease wipes out a crop collection "
            "somewhere, samples can be withdrawn and grown again. Its keepers hope it will rarely be needed, "
            "the way one hopes never to use a fire extinguisher. Only one depositor has needed it so far: in 2015 and again in 2017, researchers who could no longer maintain their seed bank in Syria because of the war there asked for deposits back and planted them in Lebanon and Morocco."),
        "main_idea": (
            "Which choice best states the central idea of the passage?",
            ["A frozen seed vault preserves crop diversity as a backup against future losses.",
             "The frozen seed vault is opened and drawn upon by its keepers nearly every single day.",
             "Seeds kept in the frozen vault lose the ability to sprout within about a year.",
             "The mountain vault was built mainly to store bars of gold rather than seeds."],
            0,
            ["Correct. The passage explains the vault as a rarely used backup that protects crop variety.",
             "The keepers hope it is rarely needed.",
             "The cold lets seeds sprout even after decades.",
             "It values seeds 'more than gold,' figuratively."],
            "The passage frames the vault as a safeguard for crop diversity."),
        "inference": (
            "The comparison to a fire extinguisher mainly suggests that the vault is",
            ["valuable precisely because it is ready even if it is rarely used",
             "dangerous and therefore risky to keep anywhere nearby",
             "drawn upon constantly throughout every month of the year",
             "useful for nothing other than literally putting out fires"],
            0,
            ["Correct. Like an extinguisher, its worth lies in readiness for a rare emergency.",
             "No danger is implied.",
             "The passage hopes it is rarely needed.",
             "The analogy is about readiness, not literal firefighting."],
            "The analogy stresses preparedness for an uncommon emergency."),
        "structure": (
            "The passage develops its main idea primarily by",
            ["explaining the vault's purpose and how its cold preserves the seeds",
             "listing, one by one, the many countries that helped build it",
             "comparing two rival seed vaults located in different regions of the world",
             "providing recipes that make use of the crops stored inside"],
            0,
            ["Correct. It describes the vault's backup purpose and the role of cold.",
             "No countries are listed.",
             "No rival vault is compared.",
             "No recipes appear."],
            "The structure explains purpose and preserving mechanism."),
        "wic": (
            "As used in the passage, the word “crawl” most nearly means",
            ["a very slow pace", "a swimming stroke", "an act of begging", "a baby's movement"],
            0,
            ["Correct. Aging slows to a very slow pace.",
             "The swimming sense does not fit.",
             "No begging is meant.",
             "The figurative 'slow pace' sense fits, not a literal baby."],
            "Slowing 'to a crawl' means to a very slow pace."),
        "evidence": (
            "Which detail best supports the claim that the cold preserves the seeds' ability to grow?",
            ["the statement that even after decades the stored seeds can still sprout",
             "the statement that the vault is built deep inside a frozen mountain",
             "the statement that the seed varieties were gathered from all around the world",
             "the statement that the vault serves as a backup against crop loss"],
            0,
            ["Correct. Sprouting after decades shows preservation of viability.",
             "The location alone does not show preserved viability.",
             "The seeds' origins do not address viability.",
             "Calling it a backup states purpose, not preservation."],
            "Preserved viability is shown by sprouting after decades."),
    },
]


# Paired passages for cross-text connections. Each: two short texts that share a
# topic but differ in stance, plus two cross-text questions.
PAIRED = [
    {
        "id": "homework",
        "text_a": ("Assigning homework in the early grades teaches children "
                   "responsibility and reinforces the day's lessons. A short, regular "
                   "task helps young students build the habit of independent work long "
                   "before the stakes are high."),
        "text_b": ("For young children, nightly homework offers little measurable "
                   "benefit and can sour their attitude toward school. Time spent on "
                   "worksheets, the author argues, would be better spent reading for "
                   "pleasure or playing outside."),
        "questions": [
            ("How would the author of Text 2 most likely respond to the claim in Text 1 that homework 'reinforces the day's lessons'?",
             ["by arguing that the benefit is small and is outweighed by drawbacks for young children",
              "by agreeing that homework is clearly essential in the early grades for every single child",
              "by insisting that young children should be assigned more worksheets, not fewer",
              "by claiming that homework has no effect on responsibility at any age whatsoever"],
             0,
             ["Correct. Text 2 says the benefit is little and the costs (souring attitudes) are real.",
              "Text 2 disagrees that homework is essential for the young.",
              "Text 2 favors reading and play over worksheets.",
              "Text 2 addresses early grades, not 'any age,' so this overstates its claim."],
             "Text 2 would counter that the reinforcing benefit is minor and outweighed for young children."),
            ("Which choice best describes the relationship between the two texts?",
             ["they reach opposing conclusions about homework in the early grades",
              "they fully agree on the clear value of homework in the early grades",
              "Text 2 mainly offers evidence that supports the conclusion of Text 1",
              "both texts argue that the amount of homework should be increased"],
             0,
             ["Correct. Text 1 favors early homework; Text 2 opposes it.",
              "They disagree rather than agree.",
              "Text 2 undercuts, not supports, Text 1.",
              "Text 2 argues for less, not more."],
             "The texts take opposing positions on the same question."),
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
        "text_a": ("Reading on screens lets students carry an entire library, search text "
                   "instantly, and adjust font size for comfort. For many learners, the "
                   "author notes, these tools make reading more accessible, not less."),
        "text_b": ("Studies suggest readers often comprehend and remember more from print "
                   "than from screens, perhaps because paper invites slower, more focused "
                   "attention. The author urges keeping print central in classrooms."),
        "questions": [
            ("Based on the texts, the two authors would most likely disagree about whether",
             ["reading on a screen is as good as print for the purpose of learning",
              "students should be permitted to read whatever kinds of texts they prefer",
              "a typical library building actually contains physical books",
              "the font size of text can be adjusted on an electronic screen"],
             0,
             ["Correct. Text 1 praises screens; Text 2 favors print for comprehension.",
              "Both assume students read.",
              "Both accept libraries hold books.",
              "Both would accept that screens adjust font size."],
             "The dispute is whether screens match print for learning."),
            ("The author of Text 2 would most likely respond to Text 1's emphasis on convenience by",
             ["acknowledging the convenience but giving priority to comprehension",
              "denying outright that screens are able to store an entire library of texts",
              "agreeing that printed books should be abandoned in the classroom",
              "claiming that the font size of screen text can never be adjusted"],
             0,
             ["Correct. Text 2 values comprehension over the conveniences Text 1 cites.",
              "Text 2 does not dispute storage capacity.",
              "Text 2 wants to keep print central.",
              "Text 2 does not make that claim."],
             "Text 2 would grant the convenience yet stress comprehension."),
        ],
    },
    {
        "id": "remote",
        "text_a": ("Remote work lets employees skip long commutes, focus without office "
                   "noise, and live where they choose. The author points to surveys in "
                   "which workers report higher satisfaction and steady productivity."),
        "text_b": ("Working from home, the author warns, can blur the line between job and "
                   "rest and weaken the casual conversations that spark new ideas. Some "
                   "collaboration, this text argues, happens best in person."),
        "questions": [
            ("Based on the texts, how do the authors differ in their overall view of remote work?",
             ["Text 1 emphasizes its benefits, while Text 2 emphasizes its drawbacks",
              "both authors conclude that remote work ought to be banned outright",
              "both authors conclude that remote work has essentially no downsides",
              "Text 1 firmly opposes remote work, while Text 2 strongly supports and defends it"],
             0,
             ["Correct. Text 1 highlights benefits; Text 2 highlights drawbacks.",
              "Neither calls for a ban.",
              "Text 2 names downsides.",
              "Their stances are reversed in this option."],
             "Text 1 stresses benefits; Text 2 stresses drawbacks."),
            ("The author of Text 2 would most likely point to which idea as a weakness of the view in Text 1?",
             ["casual in-person conversations that spark new ideas may be lost",
              "the commutes that workers face are simply too short to matter",
              "employees are, in practice, not free to choose where they live",
              "being productive while working from home is entirely impossible for anyone"],
             0,
             ["Correct. Text 2 warns that remote work weakens idea-sparking conversations.",
              "Text 1 stresses skipping long commutes, not short ones.",
              "Text 1 says workers can choose where to live.",
              "Text 2 does not claim productivity is impossible, only that some collaboration suffers."],
             "Text 2's key concern is the loss of spontaneous collaboration."),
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
        "text_a": ("Teaching cursive, the author maintains, trains fine motor skills, "
                   "lets students read historical documents, and gives them a personal, "
                   "fluent hand. Dropping it, the text warns, cuts a link to the past."),
        "text_b": ("Class time is limited, and this author argues it is better spent on "
                   "typing and clear print, the writing students will actually use. "
                   "Cursive, the text suggests, has become a charming but optional skill."),
        "questions": [
            ("Based on the texts, the two authors most clearly disagree about whether",
             ["learning cursive deserves a share of limited classroom time",
              "students ought to learn to write down their thoughts at all",
              "the practice of typing on a keyboard genuinely exists today",
              "any historical documents were ever written by hand in cursive"],
             0,
             ["Correct. Text 1 defends teaching cursive; Text 2 would spend the time elsewhere.",
              "Both assume students write.",
              "Both accept typing exists.",
              "Both accept historical documents exist."],
             "The disagreement is whether cursive warrants class time."),
            ("How would the author of Text 2 most likely respond to Text 1's concern about 'a link to the past'?",
             ["by granting the value but arguing that limited time better serves practical writing",
              "by denying that the past holds any value or interest for students at all",
              "by agreeing that cursive should remain the main focus of all writing instruction in schools",
              "by claiming that students today are simply unable to learn how to type"],
             0,
             ["Correct. Text 2 weighs the trade-off and prioritizes practical writing.",
              "Text 2 calls cursive 'charming,' not worthless.",
              "Text 2 would not center cursive.",
              "Text 2 favors teaching typing."],
             "Text 2 would acknowledge the value yet prioritize practical skills."),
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
        "text_a": ("Letter grades give students clear targets and tell colleges and "
                   "employers, at a glance, how a student performed. That clarity, the "
                   "author argues, is hard to replace."),
        "text_b": ("Grades, this author counters, can push students to chase points "
                   "instead of understanding, and a single letter hides what a learner "
                   "can actually do. Detailed feedback, the text says, teaches more."),
        "questions": [
            ("Based on the texts, the two authors most clearly disagree about whether",
             ["letter grades are an effective way to represent a student's learning",
              "students physically attend a school building during the academic year",
              "colleges receive any applications at all from prospective students",
              "written feedback can, as a practical matter, be recorded on paper"],
             0,
             ["Correct. Text 1 praises grades' clarity; Text 2 says they distort and hide learning.",
              "Both assume students attend school.",
              "Both accept colleges get applications.",
              "Both accept feedback can be written."],
             "The dispute is whether letter grades effectively represent learning."),
            ("Which choice best states how Text 2 challenges Text 1?",
             ["it argues that a single letter grade conceals what a student can really do",
              "it agrees that letter grades capture a student's understanding almost perfectly",
              "it claims that employers ignore academic records of every kind entirely",
              "it says that students ought not to receive any feedback on their work"],
             0,
             ["Correct. Text 2's key challenge is that a letter hides actual ability.",
              "Text 2 disputes that grades capture understanding.",
              "Text 2 does not make a claim about employers ignoring records.",
              "Text 2 favors detailed feedback."],
             "Text 2 challenges Text 1 by noting a letter conceals real ability."),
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
