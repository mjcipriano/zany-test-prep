"""Additional original reading passages and their comprehension questions.

This module supplements passages.py with more original prose written for this
project. Each single passage in PASSAGES2 yields five questions (main idea,
inference, text structure/purpose, words-in-context, command of evidence).
Paired passages in PAIRED2 yield cross-text questions.

As in passages.py, distractors are written to be full, plausible statements of
length comparable to the key, so the correct answer does not stand out by length.
The builders shuffle option order (seeded) so the correct choice is not always in
the same position. The correct_index values here are deliberately varied across
0, 1, 2, and 3.

A question spec is (prompt, [opt0..opt3], correct_index, [rat0..rat3], explanation).
"""
from __future__ import annotations

PASSAGES2 = [
    {
        "id": 'coral_clock', "title": 'The Coral That Keeps Time',
        "text": (
            "A coral skeleton grows in fine bands, much like the rings of a tree. Growth speeds up and slows "
            "with the seasons, so a year leaves two bands, one dense and one light. By "
            "drilling out a core "
            "from a large coral, slicing it, and counting the bands under X-ray, researchers can read a "
            "record of past seasons stretching back centuries. The bands hold more than a count of years. The "
            "chemistry trapped in each band hints at the water's temperature when it formed, because the mix "
            "of elements a coral takes up shifts slightly as the sea warms or cools. So a single old coral "
            "can serve as a kind of diary, recording conditions long before anyone thought to measure them. "
            "Reading it takes care. Bands blur, a coral that was sick or shaded grows oddly, and the chemical "
            "signal has to be checked against stretches of time for which thermometer readings exist."),
        'main_idea': (
            'Which choice best states the main idea of the passage?',
            ['Coral bands preserve a long, readable record of past ocean conditions.',
              'Coral grows faster than trees and so makes a more accurate calendar.',
              'Researchers prefer studying coral because it is easier than studying trees.',
              'Warm water is the only factor that determines how dense a coral band grows.'],
            0,
            ['Correct. The passage centers on how coral bands record and reveal past conditions.',
              'The passage compares coral to trees but never claims it grows faster.',
              'No claim of relative ease over tree study is made.',
              'The bands are tied to the seasons; warmth is never called the only factor.'],
            'The passage frames the coral as a centuries-long record that researchers learn to read.'),
        'inference': (
            'It can reasonably be inferred that the coral record is valuable mainly because it',
            ["is easier to read than a written record of the weather",
              'preserves data from times before people kept measurements',
              "gives exact temperatures that need no checking",
              "shows how healthy the whole reef was in each year"],
            1,
            ["The passage says that reading it takes care.",
              "Correct. The passage stresses conditions recorded 'before anyone thought to measure them.'",
              "The chemical signal has to be checked against thermometer readings.",
              "A sick coral grows oddly, but the record described is one of water temperature."],
            'Its value lies in capturing conditions from before instrument records existed.'),
        'structure': (
            'Which choice best describes the overall structure of the passage?',
            ["It describes a threat to coral, then calls for reefs to be protected.",
              "It tells who discovered the method, then how other researchers improved it.",
              'It compares coral to a familiar record, explains the method, then notes a difficulty.',
              "It presents two ways of reading coral, then explains why one is better."],
            2,
            ["No threat is described, and the passage makes no appeal.",
              "No discoverer is named, and no improvement is described.",
              'Correct. The passage moves from a tree-ring analogy to the band-reading method to a closing challenge.',
              "Counting bands and testing their chemistry are used together; neither is called better."],
            'The passage proceeds from analogy to method to remaining difficulty.'),
        'wic': (
            'As used in the passage, the word “record” most nearly means',
            ['the best result ever achieved',
              'a flat disc that plays music',
              'to set down in writing for the first time',
              'a preserved account of past events'],
            3,
            ["No achievement or 'best result' is meant here.",
              'The musical-disc sense does not fit the context.',
              "The noun sense, not the verb 'to record,' fits this use.",
              'Correct. The coral preserves an account of past seasons.'],
            "Here 'a record of past seasons' means a preserved account of them."),
        'evidence': (
            'Which detail best supports the idea that coral bands reveal past water temperature?',
            ['the statement that bands blur and that reading the record takes care',
              "the statement that the chemistry trapped in each band hints at the water's temperature",
              'the statement that a coral skeleton grows in fine bands like tree rings',
              'the statement that the record can stretch back several centuries'],
            1,
            ['The reading-difficulty image does not establish temperature.',
              'Correct. The trapped chemistry directly links the bands to past temperature.',
              'The tree-ring comparison concerns growth, not temperature.',
              "The record's length does not address temperature."],
            'Temperature is supported specifically by the trapped-chemistry detail.'),
    },
    {
        "id": 'canal_locks', "title": 'Stairs for Boats',
        "text": (
            "Rivers do not run level, and for centuries that simple fact kept boats from traveling far "
            "inland. A stretch of rapids or a mill weir was the end of the line. The lock changed this. A "
            "lock is a chamber with a gate at each end; a boat enters, the gates close behind it, and water "
            "is let in or drained out until the boat has risen or fallen to the level of the next stretch. "
            "String several locks together and a vessel can climb a hillside the way a person climbs a "
            "staircase, one step at a time. The engineering is humble, relying on nothing more exotic than "
            "gravity and patience. No pump is needed; the water runs downhill on its own. Yet locks knit "
            "distant towns into trading partners, and in eighteenth-century England they turned shallow "
            "rivers and hand-dug canals into the roads on which coal and pottery moved."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Locks required rare and costly materials that few towns could ever afford.',
              'Boats could always travel freely inland long before the lock was invented.',
              'Canal locks let boats overcome changes in elevation, opening inland trade.',
              'Rivers were once the fastest possible way to move goods over long distances.'],
            2,
            ['The passage stresses humble means, not rare materials.',
              'The passage says elevation once blocked inland travel.',
              'Correct. The passage explains how locks conquer elevation and thereby expand trade.',
              'The passage does not rank rivers as the fastest route.'],
            "The lock's purpose and its effect on inland commerce are the passage's focus."),
        'inference': (
            'It can reasonably be inferred that before locks existed, inland water travel was',
            ['faster than any later canal-based travel',
              'carried out mostly by very large ocean ships',
              'preferred by traders over every overland route',
              "limited by differences in a river's elevation"],
            3,
            ['No claim is made that earlier travel was faster.',
              'Ocean ships are never mentioned.',
              'Trader preferences for routes are not discussed.',
              "Correct. The passage says elevation 'blocked boats from traveling far inland.'"],
            'The opening establishes elevation as the obstacle locks later removed.'),
        'structure': (
            'The author compares a series of locks to a staircase mainly to',
            ['help readers picture how boats move up or down in steps',
              'argue that staircases should be built beside every river',
              'list the materials needed to construct a single lock chamber',
              'prove that climbing stairs is harder than operating a lock'],
            0,
            ['Correct. The staircase image clarifies the step-by-step rise and fall of boats.',
              'No argument about building staircases appears.',
              'The comparison is not a materials list.',
              'The passage does not compare difficulty of stairs and locks.'],
            'The staircase analogy is an explanatory image for stepwise elevation change.'),
        'wic': (
            'As used in the passage, the word “knit” most nearly means',
            ['furrowed in worry',
              'healed a broken bone',
              'bound together',
              'wove with yarn'],
            2,
            ["The 'furrowed brow' sense does not fit.",
              'The bone-healing sense does not fit this context.',
              'Correct. Locks bound distant towns together as trading partners.',
              'No literal yarn is involved.'],
            "To 'knit towns into trading partners' means to bind them together."),
        'evidence': (
            'Which detail best supports the claim that locks rely on simple means?',
            ['the statement that a boat enters a chamber with gates at each end and the gates close behind it',
              'the statement that distant towns became trading partners',
              'the statement that shallow rivers became roads for coal and pottery',
              'the statement that the lock relies on nothing more exotic than gravity and patience'],
            3,
            ['The chamber description explains how a lock works, not its simplicity.',
              'Trading partnerships are an effect, not evidence of simplicity.',
              'Rivers becoming highways is an effect, not evidence of simplicity.',
              "Correct. 'Nothing more exotic than gravity and patience' directly shows simple means."],
            "Simplicity is supported by the 'gravity and patience' detail."),
    },
    {
        "id": 'lichen_pioneer', "title": 'First on the Rock',
        "text": (
            "When a rock face is left bare, by a landslide or a retreating glacier, the first living thing to "
            "settle on it is often a lichen. A lichen is not one organism but two, a fungus and an alga "
            "living as a single body. The fungus grips the stone and gathers what moisture there is; the "
            "alga, sheltered inside, makes food from sunlight. Together they need no soil at all, which is "
            "the whole of their advantage. They grow slowly, some kinds less than a millimeter a year. As a lichen grows it slowly breaks down the minerals in the rock surface, and when parts of it die, the "
            "dead tissue mixes with grit to form the first thin crumbs of soil. Years later, mosses and then "
            "small plants can take root in that beginning. They do not return the favor. Taller plants shade "
            "the rock, and the lichen will likely be crowded out by the very community it made possible."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Lichens prepare bare rock for later plants by helping form the first soil.',
              'Lichens are the only living things able to survive on exposed rock surfaces.',
              'Mosses and small plants arrive on bare rock before any lichen does.',
              'Lichens compete with one another for the limited sunlight on a rock.'],
            0,
            ['Correct. The passage shows lichens building the soil that lets later plants grow.',
              'The passage does not claim lichens are the only rock survivors.',
              'The passage says lichens come first and mosses follow.',
              'Competition among lichens is not the focus.'],
            'The passage frames the lichen as a pioneer that makes soil for what comes next.'),
        'inference': (
            'It can reasonably be inferred that, without lichens, a bare rock would',
            ['produce richer soil than rock that lichens have colonized',
              'take much longer to support mosses and small plants',
              'remain forever incapable of supporting any plant life',
              'be colonized first by large trees instead of by mosses'],
            1,
            ['Lichen-free rock would have less, not richer, soil.',
              'Correct. Since lichens form the first soil, their absence would slow later plant arrival.',
              'The passage does not say plant life would be forever impossible.',
              'Large trees colonizing first contradicts the described order.'],
            'Because lichens create the first soil, their absence would delay later colonizers.'),
        'structure': (
            'The passage is organized mainly by',
            ['describing the lichen, its action on rock, and the succession it enables',
              "explaining how glaciers retreat and what plants follow the ice",
              "comparing the fungus with the alga and choosing the hardier",
              "posing a puzzle about bare rock and rejecting two answers"],
            0,
            ['Correct. It moves from what a lichen is, to how it breaks rock, to later plants.',
              "A glacier is only one example of what leaves a rock bare.",
              "The two partners are described, but the passage does not choose between them.",
              "No puzzle is posed, and no answer is rejected."],
            'The structure runs from description to action to ecological succession.'),
        'wic': (
            'As used in the passage, the word “grips” most nearly means',
            ['complains about',
              'holds firmly to',
              'understands fully',
              'seizes with fear'],
            1,
            ['Complaining is not the sense here.',
              'Correct. The fungus holds firmly to the stone.',
              "The 'comprehends' sense does not fit a fungus on rock.",
              'No fear is involved.'],
            "The fungus that 'grips the stone' holds firmly to it."),
        'evidence': (
            'Which detail best supports the claim that lichens help create soil?',
            ['the statement that the alga makes food from sunlight while sheltered inside',
              'the statement that the lichen is later crowded out by the very community it made possible',
              'the statement that the lichen breaks down the rock and its dead tissue mixes with grit',
              'the statement that a lichen is a partnership of fungus and alga living as one'],
            2,
            ["The alga's feeding explains survival, not soil formation.",
              'Being crowded out is the outcome, not the soil-making process.',
              "Correct. Broken-down rock and dead tissue mixed with grit are what the first soil is made of.",
              'The partnership detail explains what a lichen is, not soil-making.'],
            'Soil formation is supported by the rock-and-tissue detail.'),
    },
    {
        "id": 'spice_route', "title": 'The Price of Pepper',
        "text": (
            "There was a time when a handful of black peppercorns could be spent like money. Pepper grew "
            "only in distant lands, chiefly on the southwest coast of India, and by the time it reached a "
            "European market it had passed through many hands, Indian, Arab, and Venetian, each adding a "
            "markup. Merchants guarded their routes jealously and spread tall tales about how spices were "
            "harvested, partly to discourage rivals; cinnamon, buyers were told, had to be stolen from the "
            "nests of enormous birds. The high prices drove sailors to seek their own sea paths to the "
            "source, and those voyages, around Africa and across the Atlantic, redrew the map of the world. "
            "They also undid the trade that had inspired them. Once ships could carry pepper home by the ton, "
            "it stopped being rare, and the fortunes that had been built on its rarity dissolved."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Black pepper has always been a cheap and easily available kitchen ingredient.',
              'European merchants invented spices and were the first ever to harvest them.',
              'Sailors avoided long voyages because the spice trade was already too crowded.',
              'The high cost of distant spices spurred voyages that eventually made spices common.'],
            3,
            ['The passage says pepper was once valuable enough to spend like money.',
              'Merchants traded spices; they did not invent or first harvest them.',
              'The high prices drove sailors to seek new routes, not avoid voyages.',
              'Correct. The passage links costly, rare spices to voyages that made them ordinary.'],
            'The passage traces spices from costly rarity to abundance through new sea routes.'),
        'inference': (
            'It can reasonably be inferred that merchants spread tall tales about spices in order to',
            ['lower the prices that buyers were willing to pay',
              'keep competitors away from their profitable trade routes',
              'teach customers the correct way to cook with spices',
              'encourage as many new sailors as possible to enter the trade'],
            1,
            ["High prices, not lower ones, served the merchants' interest.",
              "Correct. The passage says the tales were meant 'to discourage rivals.'",
              'The tales were about harvesting, not cooking instruction.',
              'Tales discouraged rivals rather than recruiting newcomers.'],
            'The tales served to protect routes by discouraging competitors.'),
        'structure': (
            'The final sentence mainly serves to',
            ['give step-by-step directions for harvesting black pepper',
              'argue that the spice voyages should never have happened',
              'note an irony in which success undid the rarity it depended on',
              'introduce a new spice that had not been mentioned earlier'],
            2,
            ['No harvesting directions appear.',
              'The passage does not argue the voyages were a mistake.',
              'Correct. It highlights the irony that abundance dissolved the fortunes built on rarity.',
              'No new spice is introduced at the end.'],
            'The closing sentence delivers the irony of rarity undone by success.'),
        'wic': (
            'As used in the passage, the word “dissolved” most nearly means',
            ['melted into liquid',
              'broke a contract',
              'settled a dispute',
              'faded away'],
            3,
            ['No literal melting of fortunes occurs.',
              'No contract is being broken here.',
              'Settling a dispute is not the sense.',
              'Correct. The fortunes faded away as spices became common.'],
            "Fortunes that 'dissolved' faded away."),
        'evidence': (
            'Which detail best supports the claim that spices were once extremely valuable?',
            ['the statement that a handful of pepper could be spent like money',
              'the statement that merchants guarded their trade routes jealously',
              'the statement that sea voyages redrew the map of the world',
              'the statement that spices grew only in distant lands'],
            0,
            ['Correct. Pepper that passed for money directly shows its great value.',
              'Guarding routes shows protectiveness, not the value figure.',
              'Redrawing the map is an effect, not evidence of value.',
              'Distant origins explain scarcity, not value directly.'],
            'The pepper-as-money detail supports the value claim.'),
    },
    {
        "id": 'echo_bat', "title": 'Seeing With Sound',
        "text": (
            "A bat hunting in pitch darkness does not bump into things. It calls out, usually at pitches too "
            "high for humans to hear, and listens for the echoes that bounce back. From the delay between "
            "call and echo, the bat judges how far away an object is; from subtle shifts in the pitch of the "
            "returning sound, it can tell whether the object is moving toward it or away. Texture comes "
            "through as well. A moth's fluttering wing returns a different echo than a still leaf. As a bat "
            "closes on its prey it calls faster and faster, up to two hundred times a second, so that its "
            "information is never more than a few milliseconds old, and with it some bats can snatch an "
            "insect from the air in total darkness. Some moths, for their part, have ears tuned to exactly "
            "those frequencies, and drop out of the sky when they hear a bat coming."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Bats produce sounds that humans can easily hear during the night.',
              'Bats can detect only objects that are holding completely still, never ones that are moving.',
              'Bats perceive their surroundings in the dark by interpreting echoes of their own calls.',
              'Bats rely chiefly on their sharp eyesight to hunt insects after dark.'],
            2,
            ['The calls are often too high for humans to hear.',
              'Bats detect motion through shifts in the returning sound.',
              'Correct. The passage explains how bats build a sound-based picture from echoes.',
              'The passage describes hunting by sound, not eyesight.'],
            'The passage centers on echolocation as a sound-built perception of the world.'),
        'inference': (
            "It can reasonably be inferred that the delay between a bat's call and its echo tells the bat about an object's",
            ['color',
              'temperature',
              'weight',
              'distance'],
            3,
            ['Color is never linked to the echoes.',
              'Temperature is not mentioned.',
              'Weight is not part of what the echo reveals.',
              'Correct. The passage says the delay lets the bat judge how far away an object is.'],
            'The call-to-echo delay corresponds to distance.'),
        'structure': (
            "The example of the moth's wing versus a still leaf mainly serves to",
            ['illustrate how finely a bat can distinguish objects by echo',
              'prove that moths are the only prey that bats are able to catch',
              'explain why leaves make better food for bats than insects do',
              'list the steps a bat follows when building its nighttime roost'],
            0,
            ['Correct. The contrast shows the precision of echo-based perception.',
              'The passage does not limit bat prey to moths.',
              'Bats do not eat leaves; the leaf is a contrast object.',
              'No roost-building steps are given.'],
            'The moth-versus-leaf example demonstrates the precision of echolocation.'),
        'wic': (
            'As used in the passage, the word “snatch” most nearly means',
            ['glance briefly',
              'grab quickly',
              'complain sharply',
              'tear into pieces'],
            1,
            ['A brief glance does not fit the action described.',
              'Correct. The bat grabs an insect quickly from the air.',
              'No complaining is meant.',
              'Tearing into pieces is not the sense here.'],
            "To 'snatch an insect from the air' is to grab it quickly."),
        'evidence': (
            'Which detail best supports the claim that bats can sense whether an object is moving?',
            ['the statement that subtle shifts in the returning sound reveal motion toward or away',
              'the statement that bats call at pitches too high for humans to hear',
              'the statement that the bat judges distance from the delay of the echo',
              'the statement that a bat closing on its prey calls up to two hundred times a second'],
            0,
            ['Correct. Shifts in the returning sound directly indicate motion.',
              'The pitch of the call does not address motion sensing.',
              'Echo delay reveals distance, not motion direction.',
              "The 'built of sound' image is general, not motion-specific."],
            "Motion sensing is supported by the 'subtle shifts' detail."),
    },
    {
        "id": 'ledger_zero', "title": 'The Number That Was Nothing',
        "text": (
            "For much of history there was no symbol for nothing. People counted sheep and coins easily "
            "enough, but the idea of writing down an empty amount seemed pointless, even unsettling; the "
            "Greeks, who were excellent at geometry, argued about whether nothing could be something. "
            "Babylonian scribes left a gap, and later a pair of wedges, to show an empty column, but that was "
            "punctuation, not a number. The breakthrough came in India, where by the seventh century "
            "mathematicians were treating zero as a number in its own right, one that could be added, "
            "subtracted, and used to hold a place in larger figures. With zero, the difference between 5 and "
            "50 could be written clearly, and long calculations grew far simpler. The idea reached Europe by "
            "way of Arabic scholars, and only gradually displaced Roman numerals there. A "
            "concept that once felt like a riddle is now the hinge on which our whole way of writing numbers "
            "turns."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Mathematicians decided that zero should be removed entirely from written calculations.',
              'Treating zero as a true number transformed how people could write and calculate.',
              'Ancient people were unable to count sheep or coins without using zero.',
              'Zero was always understood as an ordinary number throughout all of history.'],
            1,
            ['Mathematicians embraced zero, rather than removing it.',
              'Correct. The passage shows how recognizing zero as a number reshaped writing and calculation.',
              'The passage says people counted sheep and coins easily without zero.',
              'The passage says zero was long absent and unsettling, not always understood.'],
            "Once zero counted as a number, large figures could be written clearly and long calculations 'grew far simpler.'"),
        'inference': (
            'It can reasonably be inferred that, before zero, writing large numbers clearly was',
            ['completely impossible in every case',
              'unaffected by the lack of a zero symbol',
              'more difficult than it became afterward',
              'easier than it became afterward'],
            2,
            ['People still wrote numbers before zero, so it was not impossible.',
              'The passage shows the lack of zero did affect clear writing.',
              'Correct. The passage says zero let differences like 5 and 50 be written clearly.',
              'The passage implies the opposite: zero made writing easier.'],
            'Without zero, distinguishing figures like 5 and 50 was harder.'),
        'structure': (
            'The passage develops its main idea primarily by',
            ['listing the names of the mathematicians who first studied zero as a number',
              'providing a worked example of multiplying two large numbers',
              'comparing two competing symbols once used to represent zero',
              'contrasting the older discomfort with zero against its later usefulness'],
            3,
            ['No mathematicians are named.',
              'No worked multiplication example appears.',
              'No two zero symbols are compared.',
              'Correct. It sets the early unease about zero against its eventual power.'],
            'The passage begins with people who found zero pointless or unsettling and ends with all that depends on it.'),
        'wic': (
            'As used in the passage, the word “hinge” most nearly means',
            ['a faint trace of a particular quality',
              'a crucial element on which something depends',
              'a metal joint that lets a door swing',
              'a sudden moment of doubt or hesitation'],
            1,
            ["That would be a hint. The passage says that a great deal depends on zero.",
              'Correct. Zero is the crucial element on which modern math turns.',
              'That is the literal hinge from which the image comes; zero is not a piece of metal.',
              'The doubts about zero belong to its past; the hinge is what it is now.'],
            "A door turns on its hinge. In the passage, 'our whole way of writing numbers turns' on zero."),
        'evidence': (
            'Which detail best supports the claim that zero made calculations easier?',
            ['the statement that an empty amount once seemed pointless to write',
              'the statement that zero once felt like a riddle to people',
              'the statement that long calculations grew far simpler once zero was used',
              'the statement that people counted sheep and coins easily enough'],
            2,
            ['An empty amount seeming pointless concerns the old attitude.',
              'Zero feeling like a riddle describes early confusion, not easier math.',
              "Correct. 'Long calculations grew far simpler' directly supports the claim.",
              'Counting sheep without zero does not show calculations got easier.'],
            "The claim is about calculation, and this is the statement that says how calculation changed."),
    },
    {
        "id": 'salt_marsh', "title": 'The Quiet Buffer',
        "text": (
            "Where the land meets the sea, a salt marsh can look like wasteland: flat, muddy, cut by winding "
            "channels, and smelling of sulfur at low tide. For a long time that is how it was treated. "
            "Marshes were drained for pasture and filled for ports and housing without much thought; around San Francisco Bay, more than a third of the original bay was filled in. What was lost turned out to be "
            "useful. Dense marsh grasses slow incoming waves, blunting the force of storms before they reach "
            "homes inland. The same grasses trap sediment, letting the marsh build itself upward as the sea "
            "slowly rises. Beneath the mud, roots store carbon that might otherwise warm the air. After "
            "Hurricane Sandy struck the northeastern United States in 2012, researchers estimated that "
            "coastal wetlands had prevented hundreds of millions of dollars in flood damage, a figure that "
            "surprised people who had thought of them as empty land."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Salt marshes are beautiful landscapes that people have always admired for their scenery.',
              'Draining marshes is the most effective way to defend homes from storms.',
              'Salt marshes release large amounts of stored carbon into the warming air.',
              'Plain-looking salt marshes provide valuable protection that was long overlooked.'],
            3,
            ['The passage calls the marsh drab and once-overlooked, not always admired.',
              'Draining marshes removed protection rather than providing it.',
              'The roots store carbon rather than releasing it.',
              'Correct. The passage shows the drab marsh doing protective work long unappreciated.'],
            'The passage reveals the overlooked marsh as a valuable natural protector.'),
        'inference': (
            'It can reasonably be inferred that draining and filling marshes most likely left coastal communities',
            ['more exposed to the force of storms',
              'better protected from rising seas',
              'wealthier from the carbon they stored',
              'surrounded by thicker marsh grasses'],
            0,
            ['Correct. Since marshes blunt storms, removing them would increase exposure.',
              'Draining removed the buffer, reducing protection from the sea.',
              "Stored carbon is not said to earn anyone money, and draining the marsh would not add to it.",
              'Filling marshes destroys grasses rather than thickening them.'],
            'Removing the marsh buffer would leave communities more exposed to storms.'),
        'structure': (
            'Which choice best describes how the passage is organized?',
            ["It follows a single marsh from its beginnings to its destruction.",
              "It lists the causes of coastal flooding and ranks them.",
              "It overturns a first impression by detailing the marsh's hidden benefits.",
              "It offers two ways to limit storm damage and then chooses one."],
            2,
            ["San Francisco Bay is one example; no single marsh is followed.",
              "Flooding is what the marshes hold back; its causes are not ranked.",
              'Correct. It begins with the marsh looking like wasteland, then reveals its value.',
              "Only one protection, the marsh itself, is discussed."],
            "The passage moves from a dismissive first impression to the marsh's real worth."),
        'wic': (
            'As used in the passage, the word “blunting” most nearly means',
            ['speaking too plainly',
              'making dull in color',
              'cutting in half',
              'reducing the force of'],
            3,
            ["A blunt speaker is too plain, but here the grasses are acting on waves.",
              'Color dullness is not the sense here.',
              'Cutting in half is not what the grasses do to waves.',
              'Correct. The grasses reduce the force of storms.'],
            "To be 'blunting the force' is to reduce that force."),
        'evidence': (
            'Which detail best supports the claim that marshes can keep pace with rising seas?',
            ['the statement that the grasses trap sediment, letting the marsh build itself upward',
              'the statement that the marsh can look like flat, muddy wasteland',
              'the statement that roots beneath the mud store carbon',
              'the statement that for many years marshes were drained and filled without much thought'],
            0,
            ['Correct. Trapping sediment to build upward directly shows the marsh keeping pace with the sea.',
              "The marsh's plain appearance does not address rising seas.",
              'Carbon storage is a separate benefit, not pace with the sea.',
              'Past draining concerns history, not keeping pace.'],
            'Keeping pace with the sea is supported by the sediment-trapping detail.'),
    },
    {
        "id": 'letter_home', "title": 'The Unsent Letter',
        "text": (
            "Tomas wrote the letter three times before he stopped trying to send it. In the first version he "
            "was cheerful. He listed the small triumphs of his new city, the bus route he had figured out, "
            "the bakery where they knew his order, as if homesickness were a thing he had outgrown. In the "
            "second he was honest, and the page filled with everything he missed, down to the sound of the "
            "gate at his mother's house, until it embarrassed him. The third version said almost nothing at "
            "all: the weather, a question about his sister's exams. He kept that one, folded in a drawer with "
            "his spare keys. Months later, looking for the keys, he found it and read it standing up. It was "
            "the second version he remembered, though he had thrown that one away. Writing it, he thought, "
            "was the only time he had admitted, even to himself, how far from home he felt."),
        'main_idea': (
            'Which choice best states the main idea of the passage?',
            ['Tomas writes the letters mainly to impress the friends in his new city.',
              'Writing an unsent letter helps Tomas privately acknowledge his homesickness.',
              'Tomas mails the most honest of his three letters to his family at last.',
              'Tomas decides he no longer misses his hometown now that he has moved.'],
            1,
            ['The letters are addressed home, not aimed at impressing new friends.',
              'Correct. The closing lines show the unsent writing let him admit his homesickness.',
              'He keeps the letter folded in a drawer rather than mailing it.',
              'The passage shows he does miss home, not that he stopped.'],
            'The narrative resolves on writing as a way to admit feelings to himself.'),
        'inference': (
            'It can reasonably be inferred that the first version of the letter was',
            ['more cheerful than Tomas actually felt',
              'an honest account of his deep homesickness',
              'the version he ultimately decided to send',
              'written to confess how far from home he felt'],
            0,
            ["Correct. He was cheerful 'as if homesickness were a thing he had outgrown,' though he had not.",
              'The honest account was the second version, not the first.',
              'He sent none of the versions.',
              'Confessing his homesickness describes the later realization, not the cheerful first draft.'],
            'The first draft put on cheerfulness he did not truly feel.'),
        'structure': (
            'The passage is structured mainly as',
            ['a comparison of two different cities Tomas has lived in',
              'a sequence of three drafts leading to a final realization',
              "a question about homesickness followed by several answers",
              "a series of letters, each one answered by his family"],
            1,
            ['Two cities are not compared in detail.',
              "Correct. It moves through the three versions to Tomas's closing insight.",
              "No question is asked; Tomas finds something out by rereading.",
              "None of the letters is sent, so none is answered."],
            'The arc runs through three drafts to a final realization.'),
        'wic': (
            'As used in the passage, the word “triumphs” most nearly means',
            ["trophies",
              'military victories',
              'successes',
              'celebrations with crowds'],
            2,
            ["No prize is given; a bus route and a bakery are everyday successes.",
              "The literal military sense does not fit 'small' personal wins.",
              'Correct. He lists his small successes in the new city.',
              'No crowd celebration is described.'],
            "His 'small triumphs' are small successes."),
        'evidence': (
            'Which detail best supports the idea that writing helped Tomas understand his own feelings?',
            ['the detail that the first version listed the small triumphs of his new city',
              'the detail that he wrote the letter three times before stopping',
              'the detail that he kept the third version folded in a drawer',
              'the detail that writing the words let him admit how far from home he felt'],
            3,
            ['The cheerful list hid, rather than revealed, his feelings.',
              'Writing it three times shows effort, not the self-understanding itself.',
              'Keeping the letter in a drawer does not by itself show understanding.',
              'Correct. This directly states that the writing let him admit his feelings.'],
            'Self-understanding is shown by the line about admitting how far from home he felt.'),
    },
    {
        "id": 'vote_paper', "title": 'The Secret Ballot',
        "text": (
            "It is easy to assume that voting has always been private. For a long time it was not. In much of "
            "Britain and the United States, well into the nineteenth century, people voted aloud or by a show "
            "of hands, in full view of employers, landlords, and neighbors. That openness invited pressure: a "
            "worker might think twice before voting against a boss who could see the choice, and a tenant "
            "against a landlord. Votes were also easy to buy when the buyer could watch what he was paying "
            "for. Reformers pushed for a printed ballot, marked alone and dropped in a box, so that no one "
            "need fear retaliation for an honest vote. Several Australian colonies adopted one in 1856, "
            "Britain followed in 1872, and American states began to in the 1880s. Opponents called "
            "secret voting cowardly and unmanly. The change looks minor, a matter of paper and a curtain, yet "
            "it shifted real power toward the ordinary voter, who could now decide without an audience."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Reformers opposed the printed ballot as an unnecessary change.',
              'The secret ballot freed voters to choose without fear of pressure or retaliation.',
              "The secret ballot began in Britain and spread from there to Australia.",
              'Public voting by show of hands gave ordinary workers the most power.'],
            1,
            ['Reformers pushed for the printed ballot, not against it.',
              'Correct. The passage explains how private ballots protected voters from pressure.',
              "The Australian colonies came first, in 1856; Britain followed in 1872.",
              'Public voting invited pressure on workers, reducing their power.'],
            "The passage's point is that the secret ballot protected the ordinary voter's free choice."),
        'inference': (
            'It can reasonably be inferred that public voting was a problem chiefly because it',
            ["made it hard for tenants and workers to reach the polls",
              "gave votes to people who knew little about the candidates",
              'let powerful people see and punish how others voted',
              'made the counting of votes slow and unreliable'],
            2,
            ["They could vote; the trouble was who was watching them do it.",
              "The passage is about pressure on voters, not about what they knew.",
              'Correct. The passage says open voting invited pressure and fear of retaliation.',
              'Vote-counting speed is not discussed.'],
            'The danger of public voting was exposure to pressure and punishment.'),
        'structure': (
            "The author says that the change looks like 'a matter of paper and a curtain' mainly to",
            ['argue that the reform was, in the end, not worth the trouble',
              "describe how a polling place was arranged",
              "explain why the reform took so long to spread",
              'set up a contrast with the large effect the change actually had'],
            3,
            ['The passage treats the reform as important, not pointless.',
              "The curtain is mentioned in passing; no polling place is described.",
              "No reason for delay is given; the author turns at once to the effect.",
              'Correct. The phrase downplays the change to highlight its surprisingly large effect.'],
            "The phrase sets a small-looking change against a large effect."),
        'wic': (
            'As used in the passage, the word “pressure” most nearly means',
            ['coercive influence',
              'physical force on a surface',
              'a feeling of hurry',
              'air weight in a tire'],
            0,
            ['Correct. Voters faced coercive influence from those who could see their vote.',
              'No physical force on a surface is meant.',
              'A sense of hurry does not fit the context.',
              'The tire-pressure sense is unrelated.'],
            "Here 'pressure' means coercive influence on voters."),
        'evidence': (
            'Which detail best supports the claim that public voting could intimidate voters?',
            ['the statement that the change shifted power toward the ordinary voter',
              'the statement that it is easy to assume voting has always been private',
              'the statement that a worker might think twice before voting against a watching boss',
              'the statement that reformers pushed for a printed ballot dropped in a box'],
            2,
            ['The power shift is the effect of reform, not the intimidation itself.',
              'The opening assumption does not show intimidation.',
              'Correct. The hesitant worker example directly shows intimidation under public voting.',
              "The reformers' push is the response, not evidence of intimidation."],
            'Intimidation is supported by the watching-boss example.'),
    },
    {
        "id": 'ice_core', "title": 'Bubbles of Old Air',
        "text": (
            "Each year's snowfall on a polar ice sheet does not entirely melt. It packs down under the next "
            "year's snow, traps tiny pockets of air, and slowly turns to ice. Layer settles on layer, so that "
            "drilling deep into the ice is a way of drilling back through time. Trapped in the bubbles is a "
            "sample of the very atmosphere that existed as the ice formed, including the carbon "
            "dioxide and "
            "methane it carried. By analyzing cores pulled from kilometers down, researchers can compare "
            "today's air with the air of tens of thousands of years ago; one continuous record, from a site in East Antarctica, reaches back about eight hundred thousand years. Dating a given slice "
            "takes work. Near the surface the yearly layers can be counted like tree rings, but deep in the "
            "sheet they are squeezed too thin to see, and ages have to be estimated from how ice flows and "
            "checked against layers of ash from known volcanic eruptions."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ["Polar snow melts completely each summer before the next winter's snowfall.",
              'Ice cores are useful only for measuring the present-day composition of air.',
              'Drilling into ice destroys the trapped bubbles before they can be studied.',
              'Ice cores preserve ancient air in layered bubbles that record past atmospheres.'],
            3,
            ['The passage says winter snow does not entirely melt.',
              'Cores let researchers study ancient, not just present, air.',
              'The passage describes analyzing the bubbles, not destroying them.',
              'Correct. The passage explains how layered ice traps and dates ancient air.'],
            'Layers of ice hold air from the time when they formed, so a core is a record of past atmospheres.'),
        'inference': (
            'It can reasonably be inferred that deeper layers of an ice sheet generally contain air that is',
            ['older than the air in shallower layers',
              'younger than the air in shallower layers',
              'free of any trapped gases at all',
              "identical in age to today's atmosphere"],
            0,
            ['Correct. Layers settle over time, so deeper ice formed earlier and traps older air.',
              'Deeper layers are older, not younger.',
              'The passage says bubbles trap the gases the air carried.',
              'Deeper air is from the distant past, not today.'],
            'Each year\'s layer lies on top of the last, so the deeper the ice, the older its air.'),
        'structure': (
            'The passage is organized mainly by',
            ['describing one drilling expedition from its start to its finish',
              'explaining how the ice forms, then how it is read for past air',
              'comparing two methods of drilling and recommending one of them',
              'listing the gases in ancient air and explaining where each came from'],
            1,
            ['No single expedition is described, only what cores in general can show.',
              'Correct. It first describes how layered ice forms, then how cores reveal old air.',
              'Two ways of dating ice are mentioned, but the drilling itself is not discussed.',
              'Two gases are named in passing, and nothing is said about where they came from.'],
            'The first half follows snow as it turns to ice; the second tells how the ice is read and dated.'),
        'wic': (
            'As used in the passage, the word “packs” most nearly means',
            ['presses tightly together',
              'fills up to the very brim',
              "wraps up for a long journey",
              'gathers into a crowd'],
            0,
            ['Correct. The snow presses tightly together as it turns to ice.',
              'The snow is being squeezed by the weight above it, not poured into anything.',
              "That is what a traveler does with clothes; the snow stays where it fell.",
              'That sense is for people or animals that press together, not for a layer of snow.'],
            "Snow that 'packs down' presses tightly together."),
        'evidence': (
            'Which detail best supports the claim that ice cores capture air from the distant past?',
            ['the statement that drilling deep into the ice sheet is a way of drilling back through time',
              'the statement that the bubbles hold the very atmosphere that existed as the ice formed',
              "the statement that each year's snowfall does not entirely melt",
              'the statement that deep layers are squeezed too thin to see'],
            1,
            ["The 'drilling back through time' image is a metaphor, less direct than the bubble detail.",
              'Correct. Bubbles that still hold the atmosphere of the time the ice formed directly capture past air.',
              'Snow not melting explains how layers form, not the captured air.',
              "Thin layers make dating hard; they say nothing about capturing old air."],
            'Air from the past is there to be measured only because the bubbles kept it.'),
    },
    {
        "id": 'market_day', "title": 'The Stall That Listened',
        "text": (
            "Every Saturday Mr. Owusu set out the same vegetables on the same folding table, and for years "
            "his stall was just one among many. His prices were not the lowest. What set him apart, his "
            "daughter noticed when she was old enough to work the scale, was his memory. He recalled which "
            "customer's child disliked onions, who was cooking for a crowd that weekend, who had been ill and "
            "needed something gentle. He would set aside a perfect tomato for one regular and toss an extra "
            "handful of beans into another's bag, and he never mentioned either. She asked him once how he "
            "kept it all straight, and he looked at her as if she had asked how he remembered his own "
            "address. People did not come back only for the produce. When he finally retired, the market felt "
            "larger and lonelier, though not a single other stall had closed."),
        'main_idea': (
            'Which choice best states the main idea of the passage?',
            ['The market declined because several stalls closed at around the same time.',
              "Mr. Owusu's daughter took over the stall and ran it just as he had.",
              "Mr. Owusu's attentiveness to customers, not his produce, made his stall special.",
              "Mr. Owusu succeeded mainly because his vegetables cost less than his rivals' did."],
            2,
            ['The passage notes that not a single other stall had closed.',
              'The daughter notices his gift; the passage does not say she took over.',
              'Correct. The passage stresses that customers returned because he knew and remembered them.',
              'The passage says it was not his prices that set him apart.'],
            "The passage's point is that personal attentiveness, not produce, drew customers back."),
        'inference': (
            "It can reasonably be inferred that customers valued Mr. Owusu's stall chiefly because they felt",
            ['that his prices were the lowest available',
              'rushed through their purchases quickly',
              'uncertain about the quality of his produce',
              'personally recognized and cared for'],
            3,
            ['The passage explicitly says it was not his prices.',
              'Nothing suggests customers were rushed.',
              'His setting aside perfect produce implies quality, not doubt.',
              "Correct. He remembered who had been ill and whose child disliked onions, and people 'did "
              "not come back only for the produce.'"],
            'Customers valued feeling known and cared for.'),
        'structure': (
            'The final sentence mainly serves to',
            ["suggest that the other stalls had suffered because of him",
              'show the personal loss his absence left despite no stalls closing',
              'explain the exact reasons that he chose to retire when he did',
              "explain why his daughter did not take over the stall"],
            1,
            ["No other stall closed, and nothing says that any of them did badly.",
              'Correct. It conveys the emptiness his absence created though the market was physically unchanged.',
              'His reasons for retiring are not given.',
              "The daughter's plans are not mentioned."],
            'The closing line underscores the personal loss his retirement caused.'),
        'wic': (
            'As used in the passage, the word “regular” most nearly means',
            ['a normal size of product',
              'a steady rhythm',
              'a frequent customer',
              'an ordinary soldier'],
            2,
            ['A product size is not meant here.',
              'A steady rhythm is unrelated to the context.',
              'Correct. He set aside a tomato for a frequent customer.',
              'The soldier sense does not fit a market stall.'],
            "Here 'a regular' is a frequent customer."),
        'evidence': (
            'Which detail best supports the idea that Mr. Owusu paid close attention to individual customers?',
            ['the detail that he set out the same vegetables every Saturday',
              'the detail that his stall was, for years, just one among many',
              'the detail that the market felt larger after he retired',
              "the detail that he recalled which customer's child disliked onions"],
            3,
            ['Setting out the same vegetables shows routine, not personal attention.',
              'Being one stall among many does not show attentiveness.',
              'The market feeling larger is the effect of his absence, not his attention.',
              "Correct. Remembering a specific child's dislike shows close attention to individuals."],
            "Close personal attention is shown by his recalling the child's dislike of onions."),
    },
    {
        "id": 'river_delta', "title": 'Land Made of Mud',
        "text": (
            "A great river carries more than water. It carries soil, scoured from distant hills and ground "
            "into fine particles. Where the river finally slows and meets the sea, it can no longer hold this "
            "load, and the sediment settles out, building flat new land called a delta. Over centuries a "
            "delta can grow seaward, fanning into a maze of channels and islands; much of southern Louisiana "
            "was laid down this way by the Mississippi. But the process depends on a steady supply of mud. "
            "When dams upstream trap that sediment, the delta is starved: waves carry off more land than the "
            "river replaces, and the coastline begins to retreat. The Nile delta, which grew for thousands of "
            "years, has been eroding since the Aswan High Dam was completed in 1970. Delta land also sinks "
            "under its own weight as the mud compacts, so a delta that is not being added to is losing ground "
            "in two directions at once."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['A delta is built by river sediment and shrinks when that supply is cut off.',
              "Deltas are built mainly by waves that carry sand in from the sea.",
              "Dams on great rivers do more harm than good to the people nearby.",
              'Deltas are permanent landforms that never change once they have formed.'],
            0,
            ['Correct. The passage explains deltas as sediment-built land that erodes when the supply is trapped.',
              "Waves carry land off; it is the river that brings the sediment.",
              "The passage describes what dams do to land and does not weigh their benefits to people.",
              'The passage stresses deltas are a constantly rebuilt balance, not permanent.'],
            'The passage shows deltas as sediment-dependent land that retreats when starved of mud.'),
        'inference': (
            'It can reasonably be inferred that a delta downstream of a large new dam would most likely',
            ['stop receiving any river water at all',
              'remain exactly the same size forever',
              'lose land to the sea over time',
              'gain land more quickly than before'],
            2,
            ['The dam traps sediment, not all the water.',
              'The passage says a starved delta retreats, not stays the same.',
              'Correct. Dams trap sediment, starving the delta so waves carry off more land.',
              'Reduced sediment shrinks the delta rather than speeding growth.'],
            'A sediment-starved delta would lose land to the sea.'),
        'structure': (
            'The passage is organized mainly by',
            ['comparing two famous river deltas on different continents, feature by feature',
              "giving the history of one delta, then predicting its future",
              "stating a problem with dams, then proposing a way to solve it",
              'explaining how a delta forms, then how losing sediment reverses the process'],
            3,
            ['No two deltas are compared in detail.',
              "The Mississippi and the Nile are examples; neither is followed from start to finish.",
              "No solution is proposed.",
              'Correct. It first describes delta building, then sediment loss and retreat.'],
            'The structure moves from delta formation to the reversal caused by lost sediment.'),
        'wic': (
            'As used in the passage, the word “starved” most nearly means',
            ['deprived of a needed supply',
              'made extremely hungry',
              'frozen by cold',
              'frightened into stillness'],
            0,
            ['Correct. The delta is deprived of the sediment supply it needs.',
              'The literal hunger sense does not apply to a landform.',
              'Cold and freezing are not the sense here.',
              'Fear is unrelated to the context.'],
            "A delta that is 'starved' is deprived of its needed sediment supply."),
        'evidence': (
            'Which detail best supports the claim that a delta depends on continuing sediment delivery?',
            ['the statement that the river slows where it finally meets the sea',
              'the statement that when dams trap sediment, the delta is starved and the coast retreats',
              'the statement that a river carries soil scoured from distant hills',
              'the statement that over centuries a delta can grow seaward into a maze of channels and islands'],
            1,
            ['The river slowing explains why sediment settles, not the ongoing dependence.',
              "Correct. The dam-and-retreat detail directly shows the delta's dependence on sediment supply.",
              'Carrying soil explains the source, not the dependence over time.',
              'The maze of channels describes shape, not the supply dependence.'],
            'Dependence on sediment is supported by the dam-starvation detail.'),
    },
    {
        "id": 'clock_towns', "title": 'When Noon Moved',
        "text": (
            "Before railroads, every town kept its own time, set by the sun overhead at noon. When it was "
            "twelve o'clock in Chicago it was eleven fifty in St. Louis and twelve thirty-one in Pittsburgh. "
            "A traveler crossing the country adjusted a watch town by town, and no one minded a few minutes' "
            "difference. Railroads made the patchwork intolerable. Trains ran on schedules, and a schedule "
            "means little if each station defines noon differently. A large depot might hang a row of clocks, "
            "one for each line that used it. The confusion was more than a nuisance: where two trains shared "
            "a single track, a missed connection or a misread timetable could be a matter of life and death. "
            "So the railways carved the land into broad zones, each agreeing to share a single time. People "
            "grumbled at first about clocks that no longer matched the sun. The convenience won out, and noon stopped being something you could check by looking up."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Railroads drove the shift from local sun time to shared, standardized time zones.',
              'Towns before railroads all happened to keep exactly the same time as one another by chance.',
              'Standard time zones existed long before any railroads were ever built.',
              'People universally welcomed standard time the moment it was first proposed.'],
            0,
            ['Correct. The passage explains how railway schedules forced a move to shared time zones.',
              'The passage says each town kept its own time, not the same time.',
              'Time zones came in response to railroads, not before them.',
              'The passage says people grumbled at first before accepting the change.'],
            "The passage's point is that railroads pushed local time into standardized zones."),
        'inference': (
            'It can reasonably be inferred that railroads made local sun time a problem because trains',
            ['were unable to operate during the daylight hours at all',
              'depended on schedules that required everyone to agree on the time',
              'could not run unless every town abandoned the use of clocks',
              'traveled too slowly for any timetable to matter to passengers'],
            1,
            ['Nothing suggests trains could not run in daylight.',
              'Correct. The passage says a schedule means nothing if each station defines noon differently.',
              'Standard time required shared clocks, not abandoning them.',
              'The passage stresses schedules mattered greatly, not that trains were slow.'],
            'Schedules required a shared definition of time, which local sun time prevented.'),
        'structure': (
            'The passage develops its main idea primarily by',
            ['listing the steps for setting a watch by the noon sun',
              'tracing the biography of the inventor of the clock',
              'showing a problem and the standardized solution it produced',
              "comparing two competing railway companies' timetables"],
            2,
            ['No watch-setting steps are listed.',
              "No inventor's biography is traced.",
              'Correct. It presents the scheduling problem and the time-zone solution.',
              'No two companies are compared.'],
            'The structure presents a problem followed by its standardized solution.'),
        'wic': (
            'As used in the passage, the word “carved” most nearly means',
            ['cut a roast of meat',
              'sculpted from wood',
              'wore down by erosion',
              'divided into parts'],
            3,
            ['No meat is being cut.',
              'No wood sculpting is meant.',
              'Erosion is not the sense here.',
              'Correct. The railways divided the land into broad zones.'],
            "To 'carve the land into zones' is to divide it into parts."),
        'evidence': (
            'Which detail best supports the claim that inconsistent local time could be dangerous?',
            ['the statement that a traveler adjusted a watch town by town',
              'the statement that a missed connection could be a matter of life and death',
              'the statement that each town set its time by the sun overhead at noon',
              'the statement that people grumbled about clocks no longer matching the sun'],
            1,
            ['Adjusting a watch shows inconvenience, not danger.',
              "Correct. 'A matter of life and death' directly shows the danger of inconsistent time.",
              'Setting time by the sun describes the old method, not the danger.',
              'Grumbling about clocks concerns reaction, not danger.'],
            "The danger is supported by the 'life and death' detail."),
    },
    {
        "id": 'seed_wind', "title": 'Travelers Without Legs',
        "text": (
            "A plant cannot walk, yet its seeds must somehow leave the shadow of the parent and find open "
            "ground. A seedling that sprouts under its own parent competes with it for light and water, and "
            "usually loses. Plants have arrived at a surprising range of ways around the problem. Maple seeds "
            "grow papery wings and spin away on the wind like tiny helicopters. Burdock seeds wear hooks that "
            "snag the fur of passing animals and ride for miles; the inventor of Velcro got the idea from "
            "picking them off his dog. Other seeds hide inside sweet fruit, counting on an animal to eat them "
            "and carry them off, depositing them far away with a helping of fertilizer. A few plants do the "
            "throwing themselves: the pods of the touch-me-not burst at a brush and fling their seeds a meter "
            "or more. None of these methods is reliable for any single seed. Most land in the wrong place and "
            "die, which is one reason a single plant makes so many."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Seeds always grow best directly beneath the shade of the parent plant.',
              'Wind is the only means by which any plant can spread its seeds.',
              'Plants have evolved varied methods to disperse their seeds away from the parent.',
              'Plants are able to uproot themselves and walk to find better ground.'],
            2,
            ["The passage says seeds need to leave the parent's shadow.",
              'The passage describes wind, hooks, and fruit, not wind alone.',
              'Correct. The passage surveys several strategies plants use to move their seeds.',
              'The passage opens by noting a plant cannot walk.'],
            "The passage's focus is the variety of seed-dispersal strategies."),
        'inference': (
            'It can reasonably be inferred that seeds wear hooks in order to',
            ['make the seeds heavier so they fall straight down',
              'protect the seeds from being eaten by any animal',
              'help the seeds spin like helicopters in the wind',
              'catch onto animals that carry them to new places'],
            3,
            ['Hooks aid travel, not added weight to fall straight down.',
              'Hooks help seeds catch a ride, not avoid being eaten.',
              'Spinning like a helicopter describes winged seeds, not hooked ones.',
              'Correct. The passage says hooked seeds snag passing animals and hitch a ride.'],
            'Hooks let seeds catch onto animals for transport.'),
        'structure': (
            'The passage is organized mainly by',
            ['stating a problem, then listing several solutions plants have evolved',
              'comparing two specific plant species side by side in detail',
              'giving instructions for planting seeds at the right depth',
              'arguing that wind dispersal should be studied above all others'],
            0,
            ['Correct. It poses the dispersal problem, then lists wind, hook, and fruit solutions.',
              'No two species are compared in detail.',
              'No planting instructions are given.',
              'The passage does not argue to prioritize one method.'],
            'The structure is a problem followed by a list of evolved solutions.'),
        'wic': (
            'As used in the passage, the word “snag” most nearly means',
            ['a small hidden problem',
              'tear a hole in cloth',
              'catch on',
              'obtain a bargain'],
            2,
            ["The 'hidden problem' noun sense is not used here.",
              'Tearing cloth is not the action described.',
              'Correct. The hooked seeds catch on the fur of passing animals.',
              "The 'get a bargain' sense does not fit."],
            "Here 'snag the fur' means catch on it."),
        'evidence': (
            'Which detail best supports the claim that some seeds rely on animals eating them?',
            ['the statement that some seeds grow papery wings and spin away on the wind like tiny helicopters',
              'the statement that some seeds wear hooks that snag passing fur',
              'the statement that a plant cannot walk to find open ground',
              'the statement that some seeds hide in sweet fruit so an animal eats and carries them off'],
            3,
            ['Winged seeds rely on wind, not on being eaten.',
              'Hooked seeds rely on fur, not on being eaten.',
              'The opening notes a plant cannot walk, unrelated to being eaten.',
              'Correct. Hiding in fruit to be eaten and carried directly supports the claim.'],
            'Reliance on being eaten is supported by the sweet-fruit detail.'),
    },
    {
        "id": 'almanac_farm', "title": 'Reading the Weather Before Radio',
        "text": (
            "Long before satellites mapped storms from orbit, farmers learned to read the sky and the land "
            "for signs of coming weather. A ring of haze around the moon, the smell of soil before rain, "
            "swallows flying low: such clues were gathered into almanacs and passed down through families. "
            "Much of this folk knowledge was unreliable. It mixed keen observation with superstition, and a "
            "groundhog's shadow tells nobody anything about March. Yet some of it held real wisdom. The halo "
            "around a hazy moon is made by ice crystals in high, thin cloud, and that kind of cloud often "
            "runs a day ahead of a storm front, so the conditions that produce a hazy moon truly can precede "
            "rain. Swallows fly low before rain because the insects they hunt do. Modern forecasting has not "
            "so much replaced this older watching as absorbed its best parts, trading the rooster's crow for "
            "the radar's sweep."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Folk weather signs mixed superstition with genuine insight that modern forecasting absorbed.',
              'Folk weather knowledge was entirely accurate and never mistaken in any case.',
              'Modern forecasting completely discarded every part of the older tradition of weather watching.',
              'Farmers ignored the sky and the land when trying to predict the weather.'],
            0,
            ['Correct. The passage says folk signs blended superstition and real wisdom, the best of which forecasting absorbed.',
              'The passage says much folk knowledge was unreliable.',
              'The passage says modern forecasting absorbed, not discarded, the best parts.',
              'The passage shows farmers read the sky and land closely.'],
            'The passage balances the flaws and genuine insight of folk weather signs.'),
        'inference': (
            'It can reasonably be inferred that the author regards folk weather signs as',
            ['purely superstition with no basis in real conditions',
              'a mix of useful observation and unreliable belief',
              'entirely useless and worth completely ignoring',
              'more accurate than any modern forecasting method'],
            1,
            ['Some signs, like the hazy moon, reflect real conditions.',
              'Correct. The passage says folk knowledge mixed keen observation with superstition.',
              'The passage credits some folk signs with real wisdom.',
              'The passage says forecasting absorbed the best parts, implying it is reliable.'],
            'The author views folk signs as a blend of insight and superstition.'),
        'structure': (
            "The phrase 'trading the rooster's crow for the radar's sweep' mainly serves to",
            ['capture how modern tools replaced older signs while serving the same goal',
              'argue that a crowing rooster predicts coming weather better than modern radar does',
              'list the equipment a modern weather station requires',
              'explain how radar machines are built and maintained'],
            0,
            ['Correct. The phrase contrasts old and new tools that pursue the same forecasting aim.',
              'The passage does not claim roosters beat radar.',
              'The phrase is not a list of station equipment.',
              'Radar construction is not explained.'],
            'The image expresses the shift from old signs to modern tools serving the same purpose.'),
        'wic': (
            'As used in the passage, the word “absorbed” most nearly means',
            ['softened a heavy blow',
              'took in and incorporated',
              'soaked up a spilled liquid',
              "fully occupied one's attention"],
            1,
            ["The 'cushioned an impact' sense does not fit here.",
              'Correct. Modern forecasting took in and incorporated the best of the old signs.',
              'No literal liquid is soaked up.',
              "The 'held attention' sense does not fit the context."],
            "Forecasting 'absorbed' the best parts by taking them in and incorporating them."),
        'evidence': (
            'Which detail best supports the claim that some folk weather signs had real value?',
            ['the statement that much of the folk knowledge mixed in superstition',
              'the statement that satellites now map storms from orbit',
              'the statement that the conditions producing a hazy moon truly can precede rain',
              'the statement that such clues were gathered into almanacs and passed down'],
            2,
            ['The superstition detail shows the unreliable side, not the value.',
              'Satellite mapping describes modern tools, not folk-sign value.',
              'Correct. The hazy-moon-precedes-rain detail shows a folk sign with a real basis.',
              'Gathering clues into almanacs concerns how they spread, not their accuracy.'],
            'Real value is supported by the hazy-moon-precedes-rain detail.'),
    },
    {
        "id": 'kelp_forest', "title": 'Forests Beneath the Waves',
        "text": (
            "Off some cool, rocky coasts grow forests that no hiker will ever walk through. Giant kelp, "
            "anchored to the seafloor, can stretch dozens of meters toward the surface, swaying in the "
            "current the way trees move in wind. These kelp forests shelter fish, snails, and otters, much as "
            "a woodland shelters birds and deer. Kelp grows fast, sometimes half a meter in a single day in "
            "good light. But the forest is easier to lose than its size suggests. Sea urchins eat kelp, and "
            "sea otters eat urchins. Where otters vanish, as they did along much of the Pacific coast when "
            "they were hunted for their fur, urchins multiply and graze the kelp down to bare rock, leaving "
            "what divers call an urchin barren. A barren can last for decades. The urchins that made it do "
            "not starve when the kelp is gone; they slow down and wait, and eat any new growth as it appears."),
        'main_idea': (
            'Which choice best states the central idea of the passage?',
            ['Giant kelp grows so slowly that it can take many years to reach the surface.',
              "Kelp forests lost most of their value when the fur trade ended.",
              "Kelp forests grow so fast that they soon recover from damage.",
              'Kelp forests are rich but fragile habitats that depend on a balance of species.'],
            3,
            ['The passage says kelp grows astonishingly fast, not slowly.',
              "The fur trade is mentioned only to explain why the otters vanished.",
              "A barren can last for decades, because the urchins eat new growth as it appears.",
              'Correct. The passage presents kelp forests as rich habitats whose health rests on species balance.'],
            'The passage frames kelp forests as productive yet fragile, balanced ecosystems.'),
        'inference': (
            'It can reasonably be inferred that sea otters help kelp forests by',
            ["scattering pieces of kelp that grow into new plants",
              'keeping the population of kelp-grazing urchins in check',
              "leaving scraps of food that feed the growing kelp",
              "driving away the fish that feed on the kelp"],
            1,
            ["Nothing is said about how new kelp gets started.",
              'Correct. When otters vanish, urchins multiply and graze the kelp down, so otters limit urchins.',
              "No such help is described; what matters is that otters eat urchins.",
              "The fish are said to shelter in the kelp, not to eat it."],
            'Otters help by controlling the urchins that would otherwise destroy the kelp.'),
        'structure': (
            'The passage develops its main idea primarily by',
            ["explaining how kelp is measured, then how fast it grows",
              "giving the history of the fur trade, then its effect on coastal towns",
              "describing the forest's richness, then showing how easily it can collapse",
              "comparing a kelp forest with a woodland, then choosing the richer"],
            2,
            ["The kelp's height and speed of growth are given, but not how anyone measures them.",
              "The fur trade takes up one clause, and no towns are mentioned.",
              "Correct. It first shows the thriving forest and then its collapse into a barren.",
              "The woodland shows what a kelp forest is like; the two are not ranked."],
            "The structure moves from the forest's richness to its fragility."),
        'wic': (
            'As used in the passage, the word “graze” most nearly means',
            ['touch lightly in passing',
              'scrape the skin',
              'look over quickly',
              'feed on growing plants'],
            3,
            ["That sense fits a hand that grazes a wall; the urchins are eating the kelp.",
              'Scraping skin is not the sense here.',
              "Glancing over quickly is unrelated to the urchins' action.",
              'Correct. The urchins feed on the growing kelp.'],
            "When urchins 'graze the kelp,' they feed on it."),
        'evidence': (
            'Which detail best supports the claim that a kelp forest can collapse quickly?',
            ['the statement that without otters, urchins multiply and graze the kelp to bare rock',
              'the statement that giant kelp can stretch dozens of meters toward the surface',
              'the statement that kelp forests shelter fish, snails, and otters',
              'the statement that the kelp can grow half a meter in a single day'],
            0,
            ['Correct. Urchins grazing the kelp to bare rock directly shows a collapse.',
              "The kelp's height describes its size, not a collapse.",
              'Sheltering animals describes richness, not collapse.',
              'Fast growth describes vigor, not collapse.'],
            'Collapse is supported by the urchins-graze-to-bare-rock detail.'),
    },
]


# Paired passages for cross-text connections. Each: two short texts that share a
# topic but differ in stance, plus two cross-text questions.
PAIRED2 = [
    {
        "id": "uniforms",
        "text_a": (
            "On the first day of uniforms, my daughter got dressed in four minutes. For a year she had stood at her "
            "closet each morning working out what other girls would say. Now nobody can tell whose parents shop "
            "where. What is left to notice about a student is what she does in class."),
        "text_b": (
            "The students at my school wear identical shirts, and they have learned to read shoes. They read watches "
            "too, and bags. Meanwhile the girl who used to paint her own jackets has nowhere to wear them, and her "
            "mother has paid for five polo shirts. We did not end the contest. We moved it, and we charged "
            "admission."),
        "questions": [
            ("Based on the texts, how would the author of Text 2 most likely respond to Text 1's statement that "
             "'nobody can tell whose parents shop where'?",
             ["By arguing that students should be told where to buy their shoes and bags",
              "By agreeing that students have at last stopped comparing what their families can afford",
              "By claiming that uniforms cost families less than ordinary clothes do",
              "By pointing out that students still compare the things that a uniform does not cover"],
             3,
             ["The author describes what students do and proposes no new rule.",
              "The contest did not end; the author says that it was moved.",
              "The mother who paid for five polo shirts is part of the complaint.",
              "Correct. Shoes, watches, and bags now show what the shirts used to show."],
             "Text 1 looks at the shirts, which are all alike. Text 2 looks at everything else that the students "
             "wear."),
            ("The two authors disagree most clearly about whether uniforms",
             ["cost the families of students money.",
              "save students time in the morning.",
              "keep students from judging one another by what they wear.",
              "leave students with fewer ways to show other people who they are."],
             2,
             ["Text 2 mentions the cost, but Text 1 does not deny that there is one.",
              "Text 1 mentions the four minutes, and Text 2 says nothing against it.",
              "Correct. Text 1 says that only work in class is left to notice; Text 2 says that students now 'read "
              "shoes.'",
              "Text 2 says so of the girl with the painted jackets. Text 1 does not take up the question."],
             "For a point to be in dispute, both authors must speak to it, and they must give different answers."),
        ],
    },
    {
        "id": 'self_drive',
        "text_a": ("Self-driving cars will sharply cut crashes, since most accidents trace to human error "
                   "such as distraction or fatigue. Machines do not text, tire, or drink."),
        "text_b": ("Handing driving to software raises hard questions that software cannot easily answer, "
                   "from split-second moral choices to who is at fault in a crash. Trust must be earned "
                   "slowly, and self-driving cars have not yet earned it."),
        "questions": [
            ("Based on the texts, the author of Text 2 would most likely respond to Text 1's optimism by",
             ['raising unresolved questions of responsibility and judgment',
               "arguing that software makes more driving errors than people do",
               "answering that most crashes are caused by the road, not by the driver",
               "pointing out that drivers can be trained to stay alert"],
             0,
             ['Correct. Text 2 stresses unsettled moral and liability questions.',
               "Text 2 does not compare error rates; it asks who answers for a crash.",
               "Text 2 does not dispute what causes crashes; it asks what happens when software decides.",
               "Text 2 says nothing about training drivers."],
             'Text 2 would counter the optimism with unresolved questions of judgment and fault.'),
            ('Which choice best describes the relationship between the two texts?',
             ["Text 2 explains why the human errors named in Text 1 happen so often",
               'Text 1 emphasizes a likely benefit while Text 2 emphasizes unresolved concerns',
               "Text 2 repeats the forecast in Text 1 but expects it to take longer to come true",
               "Text 2 agrees with Text 1 that drivers will soon come to trust the technology"],
             1,
             ["Text 2 is about the choices software makes, not about the mistakes of drivers.",
               'Correct. Text 1 highlights safety benefits; Text 2 highlights open concerns.',
               "Text 2 makes no forecast about crashes; its questions would remain even if there were "
               "fewer of them.",
               "Text 2 says that trust must be earned slowly, and that it has not been earned yet."],
             'Text 1 stresses a benefit; Text 2 stresses unresolved concerns.'),
        ],
    },
    {
        "id": 'wild_fire',
        "text_a": ("Letting some forest fires burn restores a natural cycle: flames clear dead brush, "
                   "return nutrients to the soil, and open the cones of certain pines, which hold their "
                   "seeds until heat releases them. Fire can be a gardener."),
        "text_b": ("Fire may do a forest good, but letting it spread gambles with homes and lives near the "
                   "forest's edge, where a shift in wind can turn a managed burn into a disaster. Some "
                   "risks are too great to accept."),
        "questions": [
            ('Based on the texts, the authors would most likely disagree about whether',
             ['allowing certain forest fires to burn is, on the whole, advisable',
               "fire clears away dead brush and returns nutrients to the soil",
               "homes near a forest should be built of materials that resist fire",
               "a managed burn can turn into a disaster when the wind shifts"],
             0,
             ['Correct. Text 1 favors letting some fires burn; Text 2 warns the risk is too great.',
               "Text 1 says so, and Text 2 allows that fire may do a forest good.",
               "Neither text discusses how homes are built.",
               "Text 2 says so, and nothing in Text 1 denies it."],
             'Their dispute is whether allowing such fires to burn is advisable.'),
            ("How would the author of Text 2 most likely respond to Text 1's image of fire as 'a gardener'?",
             ["by proposing that fires be lit only on days without wind",
               'by granting the ecological role but stressing the danger to nearby people',
               "by saying that a forest recovers faster when people replant it",
               "by arguing that fire does the soil more harm than good"],
             1,
             ["Text 2 says that the wind can shift; it calls the risk too great and proposes no rule.",
               "Correct. Text 2 allows that fire 'may do a forest good' and then puts the weight on homes "
               "and lives near the edge.",
               "Text 2 does not mention replanting.",
               "Text 2 allows that fire 'may do a forest good.'"],
             'Text 2 would weigh the ecological role against the danger to nearby communities.'),
        ],
    },
    {
        "id": 'ai_art',
        "text_a": ("Image-generating software is a powerful new tool that lets people without years of "
                   "training bring their ideas to life. Like the camera before it, it widens the circle of "
                   "people who get to make pictures."),
        "text_b": ("Image-generating software is trained on the work of human artists who were neither "
                   "asked nor paid, and it threatens the very livelihoods that produced the images it "
                   "learned from. A tool is not neutral about its source."),
        "questions": [
            ('Based on the texts, the two authors most clearly disagree about whether',
             ["people without training can make pictures with the software",
               "the software learned from pictures that were made by people",
               'image-generating software is, on balance, a welcome development',
               "artists ought to learn to use the software in their own work"],
             2,
             ["Text 1 says so, and Text 2 does not dispute it.",
               "Text 2 says so, and nothing in Text 1 denies it.",
               'Correct. Text 1 welcomes the software; Text 2 objects to its costs to artists.',
               "Neither text gives artists this advice."],
             'The dispute is whether the software is, on balance, a welcome development.'),
            ("How would the author of Text 2 most likely respond to Text 1's comparison of the software to the camera?",
             ["by agreeing that the software widens the circle but asking that it be made easier to use",
               "by pointing out that painters once objected to the camera as well",
               "by arguing that the software makes worse pictures than a camera does",
               "by arguing the comparison overlooks that the software is built from others' uncredited work"],
             3,
             ["Text 2 objects to how the software is made, not to how hard it is to use.",
               "Text 2 says nothing about how painters received the camera.",
               "Text 2 does not judge how good the pictures are.",
               "Correct. Text 2's key objection is the uncredited, unpaid use of artists' work."],
             "Text 2 would object that the analogy ignores the software's reliance on others' uncredited work."),
        ],
    },
    {
        "id": "night_light",
        "text_a": (
            "After a winter of complaints, our city should do the simple thing and put brighter lamps on every "
            "street. People walk where they can see. Drivers need to spot a child in time. Light is a basic service, "
            "like clean water, and no neighborhood should have to ask for it twice."),
        "text_b": (
            "The new lamps on our street are so bright that I can read by them in bed, which I did not ask to do. "
            "Moths circle them until dawn. Of the stars, I can now count four. Put a light at the crossing, "
            "certainly, and at the bus stop. But aim it at the ground, and leave the rest of the night alone."),
        "questions": [
            ("Based on the texts, how would the author of Text 2 most likely respond to Text 1's call for 'brighter "
             "lamps on every street'?",
             ["By saying that no street in a city needs to be lit at night",
              "By saying that light should go only where it is needed",
              "By saying that brighter lamps cost a city more than they are worth",
              "By saying that every street should be as bright as the author's own"],
             1,
             ["The author wants lights at the crossing and at the bus stop.",
              "Correct. The crossing and the bus stop should have light, and 'the rest of the night' should be left "
              "alone.",
              "The author complains of lost sleep and lost stars. Money is not mentioned.",
              "The brightness of that street is what the author complains about."],
             "Text 2 is not against light. It asks for less of it, in fewer places, aimed at the ground."),
            ("With which statement would both authors most likely agree?",
             ["A city should light all of its streets equally well.",
              "Bright lamps at night are bad for sleep and for wildlife.",
              "Some places in a city ought to be lit at night.",
              "People feel safer on a street that has few lamps."],
             2,
             ["This is the view of Text 1. Text 2 would light a few places and leave the others dark.",
              "Text 2 speaks of its author's bedroom and of moths; Text 1 mentions no harm.",
              "Correct. Text 1 would light every street, and Text 2 says 'certainly' to a light at the crossing.",
              "Text 1 says that people walk where they can see, and Text 2 does not speak of feeling safe."],
             "Even the author who dislikes the new lamps would put a light at the crossing and at the bus stop."),
        ],
    },
    {
        "id": "ancient_diet",
        "text_a": (
            "If you want to know what people ate four thousand years ago, ask the people. Teeth form in childhood, "
            "bones are renewed all through life, and both hold chemical traces of the food that built them. A broken "
            "pot shows what somebody cooked once. A skeleton shows what one person actually ate, year after year."),
        "text_b": (
            "The chemistry of a skeleton can tell us that someone ate a good deal of seafood. It cannot tell us that "
            "the fish was dried for the winter, or eaten with wild onions. For that we need the rest of the site: "
            "the knives, the cooking pits, the burned seeds in the hearth. Bones answer one question. They do not "
            "know that there are others."),
        "questions": [
            ("Based on the texts, how would the author of Text 2 most likely respond to Text 1's claim that a "
             "skeleton shows 'what one person actually ate'?",
             ["By saying that the traces of food in bones are too faint to be of any use",
              "By saying that knives and burned seeds tell us little about what people ate",
              "By saying that it shows only part of the answer, which the rest of a site can fill in",
              "By saying that a broken pot is a better guide than a skeleton to how much seafood people ate"],
             2,
             ["The author accepts that bones can show that someone ate a good deal of seafood.",
              "Those are the finds that the author says we need.",
              "Correct. The knives, the pits, and the burned seeds supply what bones leave out.",
              "Text 2 says that bones can show this, and it does not mention pots."],
             "The author grants what bones can tell and then lists what they cannot."),
            ("The two authors disagree most clearly about whether",
             ["skeletons are enough to tell us what ancient people ate.",
              "food leaves chemical traces in bones and teeth.",
              "ancient people dried some of their fish for the winter.",
              "objects found at a site can show something about cooking."],
             0,
             ["Correct. Text 1 says to 'ask the people'; Text 2 says that bones answer only one question.",
              "Both accept this. Text 2 even gives an example.",
              "Text 2 gives this as something that bones could not show. Text 1 does not speak of it.",
              "Text 1 grants that a pot shows what somebody cooked once."],
             "They agree about how bones work. What they dispute is how far bones can take us without the rest of "
             "the site."),
        ],
    },
    {
        "id": 'gig_work',
        "text_a": ("App-based gig work offers flexibility that traditional jobs rarely match: workers "
                   "choose their own hours and can earn around other commitments. For many, that freedom "
                   "is the whole appeal."),
        "text_b": ("The freedom of gig work often comes without the protections of steady employment, such "
                   "as sick pay or a guaranteed wage. Flexibility can quietly shift risk from the company "
                   "onto the worker."),
        "questions": [
            ('Based on the texts, the two authors most clearly disagree about whether',
             ["people take up gig work because they can choose their own hours",
               "companies should have to pay gig workers for days when they are ill",
               'the flexibility of gig work is, on balance, a good deal for workers',
               "steady jobs usually come with sick pay and a guaranteed wage"],
             2,
             ["Text 1 calls that freedom the whole appeal, and Text 2 does not deny that it attracts people.",
               "Text 2 says that sick pay is often missing but proposes no rule, and Text 1 does not take "
               "up the question.",
               'Correct. Text 1 praises the flexibility; Text 2 warns it shifts risk to workers.',
               "Text 2 says so, and nothing in Text 1 denies it."],
             'The dispute is whether gig flexibility is, on balance, a good deal.'),
            ("How would the author of Text 2 most likely respond to Text 1's emphasis on freedom?",
             ["by pointing out that steady jobs now offer the same freedom",
               "by saying that the apps, not the workers, really decide the hours",
               "by arguing that most gig workers would rather have a steady job",
               'by acknowledging the freedom but noting it often lacks key protections'],
             3,
             ["Text 2 credits steady jobs with protections, not with freedom.",
               "Text 2 grants that gig work offers freedom; it does not say that the apps take it away.",
               "Text 2 does not say what the workers themselves would prefer.",
               'Correct. Text 2 grants the flexibility yet stresses missing protections like sick pay.'],
             'Text 2 would concede the freedom while stressing the lost protections.'),
        ],
    },
    {
        "id": 'museum_return',
        "text_a": ("Great museums gather treasures from many cultures under one roof, letting visitors "
                   "study the whole human story in a single visit. That shared access belongs to everyone."),
        "text_b": ("Many of the treasures in great museums were taken from their homelands during periods "
                   "of conquest, often without consent. Returning them respects the communities that "
                   "created them, even at the cost of a museum's completeness."),
        "questions": [
            ('Based on the texts, the authors would most likely disagree about whether',
             ['museums should keep objects gathered from many different cultures',
               "visitors can learn from seeing many cultures under one roof",
               "some treasures in great museums were taken during periods of conquest",
               "great museums ought to be free for everyone who visits them"],
             0,
             ['Correct. Text 1 defends keeping such collections; Text 2 argues for returning many objects.',
               "Text 1 says so, and Text 2 admits that a return would cost a museum its completeness.",
               "Text 2 says so, and nothing in Text 1 denies it.",
               "Text 1 speaks of access that belongs to everyone, but neither text discusses the price of "
               "a ticket."],
             'The dispute is whether museums should keep objects gathered from many cultures.'),
            ("How would the author of Text 2 most likely respond to Text 1's claim that shared access "
             "'belongs to everyone'?",
             ["by saying that good copies of the treasures would serve visitors just as well",
               'by arguing that access does not justify keeping objects taken without consent',
               "by agreeing, provided that each label says where the object came from",
               "by pointing out that most people cannot afford to travel to a great museum"],
             1,
             ["Text 2 does not mention copies.",
               'Correct. Text 2 would say shared access cannot justify retaining objects taken without consent.',
               "Text 2 calls for treasures to be returned, not for better labels.",
               "Text 2 is concerned with how the treasures were obtained, not with what a visit costs."],
             'Text 2 would answer that broad access does not justify keeping objects taken without consent.'),
        ],
    },
]
