"""Three poems and two pieces of short fiction written for AP English Literature.

The exam uses more twentieth-century and later writing than earlier writing, and nothing
first published after 1930 is out of copyright in the United States in 2026, so these five
stand in for recent work. They were written for this app in December 2026, imitate no
particular writer, and their title lines say what they are. The people and places in them
are invented.

A text here is edited by hand; the questions on it (lit_reading3) quote it, and
tools/tests/test_lit3.py checks every quotation.
"""

WRITTEN = 2026

TEXTS = {
    "shallow": """\
My father at fifty-three, in goggles,
holds the edge of the pool with both hands
the way he holds a ladder for someone else.
It is six in the morning. The lanes belong
to retired teachers, who go up and back
and do not look at him. He thinks they do.

This is a man who has rewired a house.
He has pulled his own tooth. He learned English
from the sides of paint cans, and still says satin
when he means that a day went well.

He has told me about the river twice,
both times as if it had happened to a cousin.

So I don’t say it’s easy. I say, Lie back.
I put one hand beneath his shoulder blades
and one beneath his waist, and he is lighter
than I was ready for.
His feet go down. We start again.
His feet go down. We start again.

Don’t let go, he tells the ceiling,
in the voice I used on the bicycle
in the lot behind the paint store, when he ran
beside me with his hand on the seat,
shouting that he had me, he had me,
long after he had taken it away.

I’ve got you, I say. His ears are under.
He can’t hear a word of it.
I hold both my hands up
where he can see them.""",

    "picker": """\
The scanner on my wrist says 40-C-6
and gives me nineteen seconds. I go.
One whisk. One box of birthday candles.
One plastic owl, to frighten smaller birds.
They ride together in a yellow tote
with nothing to say to one another

until I start. The owl is for a man
who has been losing to the same three crows
since spring. The candles are his too. The whisk
is for his daughter, who is moving out
of someone’s kitchen into one of her own.
8-F-30, says the scanner. I’m behind.

By two a.m. I’ve introduced a crib
to a carton of ear plugs. I’ve married off
a snow shovel and six good wineglasses.
No one has asked for this. The scanner knows
what it needs to: a thing, a shelf, a time.
It has never once been wrong about a shelf.

Near four it sends me for a child’s umbrella,
red, with a handle like the neck of a duck,
and when the label prints, it is my street.
Two numbers down from mine. I know the house.
I’ve never seen a child go in or out.
There is a woman. Sometimes there’s a dog.

For once I don’t have anything to add.
I stand there till my wrist begins to buzz.
Packing is someone else’s job, at the far end.
I carry the duck down there, tear off more paper
than it needs, and lay it down, facing up.""",

    "interpreter": """\
The doctor says there is a growth.
He says it to me, as they all do,

and I turn to the woman and have to choose.
Our language has two words. One belongs to hospitals.

The other you could say about a boy,
or barley. English has the one, and he has set it down

between us like a coin that might be anyone’s.
She is watching my mouth. She has ironed her blouse for this.

I say the second word. I give the size
in centimeters. Numbers cross over

without being searched. I say the rest: the scan,
the Thursday, the form. She is quiet, and then she asks

whether she ought to water it.
There is a chart of the ear on the wall. I read it.

What did she say? the doctor asks, his pen
already on the line where her answer goes.

She understands, I tell him,
and he writes it down. In that whole morning

it is the one thing I have said in my own words.

Then the long hall, the elevator, the lot.
Outside, she takes my sleeve and says the first word,

the hospital’s, softly, twice,
the way you would teach it to a child,

then pats my hand and walks off, very straight,
between the cars. She had come by bus.""",

    "boat": """\
My mother won the boat in October, from the Lutherans. We were not Lutherans. She had bought one ticket, for two dollars, because the boy selling them outside the feed store had a cold, and she forgot about it until a man named Dale telephoned during supper to ask how wide our driveway was.

It was a fiberglass runabout, sixteen feet long, white over blue, on its own trailer. The nearest water was a reservoir, and that year the reservoir was a field with a dock in it. People drove out on Sundays to look at the dock. My father walked once around the boat with his hands in his back pockets and said, “Well, it’s paid for,” which from him was a speech.

My mother put an ad in the paper that same week. She kept the household accounts in a green book, in pencil, so that they could be corrected, and the boat went into the book at nineteen hundred dollars, in the column for money that was coming.

Nobody called. In March my father began to wax it. He did this on Sundays after the dishes, in small circles, as if he were trying not to wake it. Then he bought a secondhand anchor. When my mother asked him what the anchor was for, he considered the question and said that it was for stopping. By May we were eating supper out there some evenings, the four of us on the red vinyl seats with our plates in our laps, a little higher than the neighbors. My father sat behind the wheel. He never pretended to steer. My brother made engine noises until he was told to quit, and it was my mother who told him, and not right away.

The buyer came in June, from two counties over, in a truck with a good hitch. He ran his palm along the hull and could find nothing wrong with it. The ad said nineteen hundred, he said, and he had nineteen hundred, and he took it out and squared the edges of it on the hood.

“Twenty-six,” said my mother.

The man looked at my father. My father looked at the anchor.

“Ma’am, the paper says—”

“That’s an old paper,” she said. “He’s waxed it since.”

I was twelve, and I was ashamed of her. I thought I was seeing what the green book had made of a person, and I went around the side of the house so that I would not have to watch her run off the only man in the state who wanted a boat. I could hear her, though. He went to twenty-two, and then, because he had driven all that way, to twenty-four, and each time she gave him the same number, pleasantly, like someone reading it off the side of a box.

When the truck had gone she came and found me. “Well, don’t stand there,” she said. “It’s getting cold, and your father’s already aboard.”

It was years before I thought to look in the green book. The nineteen hundred had been rubbed out, hard enough to thin the paper. She had not written anything in its place.""",

    "line": """\
The paper charged eleven dollars a line, and a line was forty-three characters, counting the spaces. Dolores had this from the woman at the paper, a Mrs. Pruitt, who had been very patient. “Father of Ruth, Dolores and Martin” left nine of them empty. So “beloved” was free. That was Dolores’s point.

“It isn’t a question of the money,” said Ruth, from Tucson.

“I know it isn’t. I’m saying there’s room.”

“There’s room for ‘devoted,’” said Martin.

For a moment nobody spoke in any of the three kitchens. Then Martin, who taught eighth-grade science, explained. “Beloved” was about the three of them. It said what they felt, or what somebody reading the paper over breakfast would suppose they felt. “Devoted” was about him. It made a claim.

“Then I’d want to see the data,” Ruth said.

Nobody mentioned the four years that began in 1986. It had been settled, at no particular time, that they would not be mentioned, and leaving them out had become a thing the family did together, like grace. In Dolores’s draft their father had given thirty-eight years to the railroad. He had given it thirty-four. Ruth had seen this at once and was waiting to find out whether Martin would. Martin had seen it, and had corrected the spelling of “Burlington.”

“He came home,” Dolores said. It was as far as she would go. “You can say that for him. There’s plenty that don’t.”

“You can’t put that in an obituary.”

“I’m not putting it in, Ruth. I’m saying it.”

So they went down the thing together. The fishing stayed; he had fished. “Member” of First Methodist became “attended,” at Martin’s request. “After a short illness” stayed as well, though Dolores, who had driven him to the illness two mornings a week since April, let out a breath when it was read, and Ruth, in Tucson, heard the breath, and for once did not ask. She had an envelope in front of her, from the gas company, and she was writing on the back of it.

At ten minutes to five Dolores got Mrs. Pruitt on the line with the others, and Mrs. Pruitt read it back to them the way she read everybody’s back, in a level voice, saying the commas. She did the survivors. She did the visiting hours. When she came to the end she waited, and they could hear a radio going somewhere behind her, and a person laughing at it.

“Now, you do have nine characters left on line six,” she said. “Some people like to know.”

“Beloved” is seven, and one for the space. So is “devoted.” Dolores, who had counted them out on her fingers that morning and again at noon, said nothing at all. She had said it. Martin said that he was sure it was fine the way it was.

“What do people put?” said Ruth.""",
}

CREDITS = {
    "shallow": {"title": "Shallow End", "kind": "poem"},
    "picker": {"title": "Picker", "kind": "poem"},
    "interpreter": {"title": "Interpreter, Room 6", "kind": "poem"},
    "boat": {"title": "The Boat", "kind": "prose"},
    "line": {"title": "By the Line", "kind": "prose"},
}
