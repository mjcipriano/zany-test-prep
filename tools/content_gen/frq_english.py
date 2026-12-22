"""Free-response practice for AP English Language, AP English Literature and AP CSP.

``ITEMS`` follows ``free_response.py``. What the formats rest on, and where each text was
taken from, is recorded in ``docs/fragments/frq-english.md``.

The public-domain passages in ``TEXTS`` were cut by script from the Project Gutenberg
editions named beside them (GITenberg mirrors): only line wrapping, quotation marks, dashes
and italic markers were changed, plus the two corrections noted. Do not retype them.
The essays quote them with double curly quotation marks, and
``tools/tests/test_frq_english.py`` looks up every quotation, so a quotation from anywhere
else has to be added to the list of checked sentences there.
"""
from __future__ import annotations

from . import figures as fg

TEXTS = {
    # The Papers and Writings of Abraham Lincoln, Complete (3253). One full stop missing from the edition is supplied ("part in it. And while").
    'lincoln': (
        'But the proclamation, as law, either is valid or is not valid. If it is not valid it needs no retraction. If it is valid it '
        'cannot be retracted, any more than the dead can be brought to life. Some of you profess to think its retraction would operate '
        'favorably for the Union, why better after the retraction than before the issue? There was more than a year and a half of '
        'trial to suppress the rebellion before the proclamation was issued, the last one hundred days of which passed under an '
        'explicit notice that it was coming, unless averted by those in revolt returning to their allegiance. The war has certainly '
        'progressed as favorably for us since the issue of the proclamation as before.\n'
        '\n'
        'I know, as fully as one can know the opinions of others, that some of the commanders of our armies in the field, who have '
        'given us our most important victories, believe the emancipation policy and the use of colored troops constitute the heaviest '
        'blows yet dealt to the rebellion, and that at least one of those important successes could not have been achieved when it was '
        'but for the aid of black soldiers.\n'
        '\n'
        'Among the commanders who hold these views are some who have never had any affinity with what is called “Abolitionism,” or '
        'with “Republican Party politics,” but who hold them purely as military opinions. I submit their opinions are entitled to some '
        'weight against the objections often urged that emancipation and arming the blacks are unwise as military measures, and were '
        'not adopted as such in good faith.\n'
        '\n'
        'You say that you will not fight to free negroes. Some of them seem willing to fight for you; but no matter. Fight you, then, '
        'exclusively, to save the Union. I issued the proclamation on purpose to aid you in saving the Union. Whenever you shall have '
        'conquered all resistance to the Union, if I shall urge you to continue fighting, it will be an apt time then for you to '
        'declare you will not fight to free negroes. I thought that in your struggle for the Union, to whatever extent the negroes '
        'should cease helping the enemy, to that extent it weakened the enemy in his resistance to you. Do you think differently? I '
        'thought that whatever negroes can be got to do as soldiers, leaves just so much less for white soldiers to do in saving the '
        'Union. Does it appear otherwise to you? But negroes, like other people, act upon motives. Why should they do anything for us '
        'if we will do nothing for them? If they stake their lives for us they must be prompted by the strongest motive, even the '
        'promise of freedom. And the promise, being made, must be kept.\n'
        '\n'
        'The signs look better. The Father of Waters again goes unvexed to the sea. Thanks to the great Northwest for it; nor yet '
        'wholly to them. Three hundred miles up they met New England, Empire, Keystone, and Jersey, hewing their way right and left. '
        'The sunny South, too, in more colors than one, also lent a helping hand. On the spot, their part of the history was jotted '
        'down in black and white. The job was a great national one, and let none be slighted who bore an honorable part in it. And '
        'while those who have cleared the great river may well be proud, even that is not all. It is hard to say that anything has '
        'been more bravely and well done than at Antietam, Murfreesboro, Gettysburg, and on many fields of less note. Nor must Uncle '
        'Sam’s web-feet be forgotten. At all the watery margins they have been present; not only on the deep sea, the broad bay, and '
        'the rapid river, but also up the narrow, muddy bayou, and wherever the ground was a little damp, they have been and made '
        'their tracks. Thanks to all. For the great Republic—for the principle it lives by and keeps alive—for man’s vast '
        'future—thanks to all.\n'
        '\n'
        'Peace does not appear so distant as it did. I hope it will come soon, and come to stay, and so come as to be worth the '
        'keeping in all future time. It will then have been proved that among freemen there can be no successful appeal from the '
        'ballot to the bullet, and that they who take such appeal are sure to lose their case and pay the cost. And there will be some '
        'black men who can remember that with silent tongue, and clinched teeth, and steady eye, and well-poised bayonet, they have '
        'helped mankind on to this great consummation; while I fear there will be some white ones unable to forget that with malignant '
        'heart and deceitful speech they have striven to hinder it.'
    ),
    # The History of Woman Suffrage, volume IV (29870)
    'stanton': (
        'The point I wish plainly to bring before you on this occasion is the individuality of each human soul—our Protestant idea, '
        'the right of individual conscience and judgment—our republican idea, individual citizenship. In discussing the rights of '
        'woman, we are to consider, first, what belongs to her as an individual, in a world of her own, the arbiter of her own '
        'destiny, an imaginary Robinson Crusoe with her woman Friday on a solitary island. Her rights under such circumstances are to '
        'use all her faculties for her own safety and happiness.\n'
        '\n'
        'Secondly, if we consider her as a citizen, as a member of a great nation, she must have the same rights as all other members, '
        'according to the fundamental principles of our Government.\n'
        '\n'
        'Thirdly, viewed as a woman, an equal factor in civilization, her rights and duties are still the same—individual happiness '
        'and development.\n'
        '\n'
        'Fourthly, it is only the incidental relations of life, such as mother, wife, sister, daughter, which may involve some special '
        'duties and training. In the usual discussion in regard to woman’s sphere, such men as Herbert Spencer, Frederick Harrison and '
        'Grant Allen uniformly subordinate her rights and duties as an individual, as a citizen, as a woman, to the necessities of '
        'these incidental relations, some of which a large class of women never assume. In discussing the sphere of man we do not '
        'decide his rights as an individual, as a citizen, as a man, by his duties as a father, a husband, a brother or a son, some of '
        'which he may never undertake. Moreover he would be better fitted for these very relations, and whatever special work he might '
        'choose to do to earn his bread, by the complete development of all his faculties as an individual. Just so with woman. The '
        'education which will fit her to discharge the duties in the largest sphere of human usefulness, will best fit her for '
        'whatever special work she may be compelled to do.\n'
        '\n'
        'The isolation of every human soul and the necessity of self-dependence must give each individual the right to choose his own '
        'surroundings. The strongest reason for giving woman all the opportunities for higher education, for the full development of '
        'her faculties, her forces of mind and body; for giving her the most enlarged freedom of thought and action; a complete '
        'emancipation from all forms of bondage, of custom, dependence, superstition; from all the crippling influences of fear—is the '
        'solitude and personal responsibility of her own individual life. The strongest reason why we ask for woman a voice in the '
        'government under which she lives; in the religion she is asked to believe; equality in social life, where she is the chief '
        'factor; a place in the trades and professions, where she may earn her bread, is because of her birthright to '
        'self-sovereignty; because, as an individual, she must rely on herself....\n'
        '\n'
        'To throw obstacles in the way of a complete education is like putting out the eyes; to deny the rights of property is like '
        'cutting off the hands. To refuse political equality is to rob the ostracized of all self-respect, of credit in the market '
        'place, of recompense in the world of work, of a voice in choosing those who make and administer the law, a choice in the jury '
        'before whom they are tried, and in the judge who decides their punishment. Shakespeare’s play of Titus and Andronicus '
        'contains a terrible satire on woman’s position in the nineteenth century—“Rude men seized the king’s daughter, cut out her '
        'tongue, cut off her hands, and then bade her go call for water and wash her hands.” What a picture of woman’s position! '
        'Robbed of her natural rights, handicapped by law and custom at every turn, yet compelled to fight her own battles, and in the '
        'emergencies of life to fall back on herself for protection....'
    ),
    # Virginibus Puerisque and Other Papers (386)
    'stevenson_a': (
        'When gas first spread along a city, mapping it forth about evenfall for the eye of observant birds, a new age had begun for '
        'sociality and corporate pleasure-seeking, and begun with proper circumstance, becoming its own birthright. The work of '
        'Prometheus had advanced by another stride. Mankind and its supper parties were no longer at the mercy of a few miles of '
        'sea-fog; sundown no longer emptied the promenade; and the day was lengthened out to every man’s fancy. The city-folk had '
        'stars of their own; biddable, domesticated stars.'
    ),
    # the same
    'stevenson_b': (
        'The word electricity now sounds the note of danger. In Paris, at the mouth of the Passage des Princes, in the place before '
        'the Opera portico, and in the Rue Drouot at the Figaro office, a new sort of urban star now shines out nightly, horrible, '
        'unearthly, obnoxious to the human eye; a lamp for a nightmare! Such a light as this should shine only on murders and public '
        'crime, or along the corridors of lunatic asylums, a horror to heighten horror. To look at it only once is to fall in love '
        'with gas, which gives a warm domestic radiance fit to eat by. Mankind, you would have thought, might have remained content '
        'with what Prometheus stole for them and not gone fishing the profound heaven with kites to catch and domesticate the wildfire '
        'of the storm. Yet here we have the levin brand at our doors, and it is proposed that we should henceforward take our walks '
        'abroad in the glare of permanent lightning.'
    ),
    # The Garden Party and Other Stories (1429)
    'voyage': (
        'The Picton boat was due to leave at half-past eleven. It was a beautiful night, mild, starry, only when they got out of the '
        'cab and started to walk down the Old Wharf that jutted out into the harbour, a faint wind blowing off the water ruffled under '
        'Fenella’s hat, and she put up her hand to keep it on. It was dark on the Old Wharf, very dark; the wool sheds, the cattle '
        'trucks, the cranes standing up so high, the little squat railway engine, all seemed carved out of solid darkness. Here and '
        'there on a rounded wood-pile, that was like the stalk of a huge black mushroom, there hung a lantern, but it seemed afraid to '
        'unfurl its timid, quivering light in all that blackness; it burned softly, as if for itself.\n'
        '\n'
        'Fenella’s father pushed on with quick, nervous strides. Beside him her grandma bustled along in her crackling black ulster; '
        'they went so fast that she had now and again to give an undignified little skip to keep up with them. As well as her luggage '
        'strapped into a neat sausage, Fenella carried clasped to her her grandma’s umbrella, and the handle, which was a swan’s head, '
        'kept giving her shoulder a sharp little peck as if it too wanted her to hurry... Men, their caps pulled down, their collars '
        'turned up, swung by; a few women all muffled scurried along; and one tiny boy, only his little black arms and legs showing '
        'out of a white woolly shawl, was jerked along angrily between his father and mother; he looked like a baby fly that had '
        'fallen into the cream.\n'
        '\n'
        'Then suddenly, so suddenly that Fenella and her grandma both leapt, there sounded from behind the largest wool shed, that had '
        'a trail of smoke hanging over it, “Mia-oo-oo-O-O!”\n'
        '\n'
        '“First whistle,” said her father briefly, and at that moment they came in sight of the Picton boat. Lying beside the dark '
        'wharf, all strung, all beaded with round golden lights, the Picton boat looked as if she was more ready to sail among stars '
        'than out into the cold sea. People pressed along the gangway. First went her grandma, then her father, then Fenella. There '
        'was a high step down on to the deck, and an old sailor in a jersey standing by gave her his dry, hard hand. They were there; '
        'they stepped out of the way of the hurrying people, and standing under a little iron stairway that led to the upper deck they '
        'began to say good-bye.\n'
        '\n'
        '“There, mother, there’s your luggage!” said Fenella’s father, giving grandma another strapped-up sausage.\n'
        '\n'
        '“Thank you, Frank.”\n'
        '\n'
        '“And you’ve got your cabin tickets safe?”\n'
        '\n'
        '“Yes, dear.”\n'
        '\n'
        '“And your other tickets?”\n'
        '\n'
        'Grandma felt for them inside her glove and showed him the tips.\n'
        '\n'
        '“That’s right.”\n'
        '\n'
        'He sounded stern, but Fenella, eagerly watching him, saw that he looked tired and sad. “Mia-oo-oo-O-O!” The second whistle '
        'blared just above their heads, and a voice like a cry shouted, “Any more for the gangway?”\n'
        '\n'
        '“You’ll give my love to father,” Fenella saw her father’s lips say. And her grandma, very agitated, answered, “Of course I '
        'will, dear. Go now. You’ll be left. Go now, Frank. Go now.”\n'
        '\n'
        '“It’s all right, mother. I’ve got another three minutes.” To her surprise Fenella saw her father take off his hat. He clasped '
        'grandma in his arms and pressed her to him. “God bless you, mother!” she heard him say.\n'
        '\n'
        'And grandma put her hand, with the black thread glove that was worn through on her ring finger, against his cheek, and she '
        'sobbed, “God bless you, my own brave son!”\n'
        '\n'
        'This was so awful that Fenella quickly turned her back on them, swallowed once, twice, and frowned terribly at a little green '
        'star on a mast head. But she had to turn round again; her father was going.\n'
        '\n'
        '“Good-bye, Fenella. Be a good girl.” His cold, wet moustache brushed her cheek. But Fenella caught hold of the lapels of his '
        'coat.\n'
        '\n'
        '“How long am I going to stay?” she whispered anxiously. He wouldn’t look at her. He shook her off gently, and gently said, '
        '“We’ll see about that. Here! Where’s your hand?” He pressed something into her palm. “Here’s a shilling in case you should '
        'need it.”\n'
        '\n'
        'A shilling! She must be going away for ever! “Father!” cried Fenella. But he was gone. He was the last off the ship. The '
        'sailors put their shoulders to the gangway. A huge coil of dark rope went flying through the air and fell “thump” on the '
        'wharf. A bell rang; a whistle shrilled. Silently the dark wharf began to slip, to slide, to edge away from them. Now there '
        'was a rush of water between. Fenella strained to see with all her might. “Was that father turning round?”—or waving?—or '
        'standing alone?—or walking off by himself? The strip of water grew broader, darker. Now the Picton boat began to swing round '
        'steady, pointing out to sea. It was no good looking any longer. There was nothing to be seen but a few lights, the face of '
        'the town clock hanging in the air, and more lights, little patches of them, on the dark hills.'
    ),
    # The Wife of his Youth and Other Stories (11057)
    'chesnutt': (
        '“Such devotion and confidence are rare even among women. There are many who would have searched a year, some who would have '
        'waited five years, a few who might have hoped ten years; but for twenty-five years this woman has retained her affection for '
        'and her faith in a man she has not seen or heard of in all that time.\n'
        '\n'
        '“She came to me to-day in the hope that I might be able to help her find this long-lost husband. And when she was gone I gave '
        'my fancy rein, and imagined a case I will put to you.\n'
        '\n'
        '“Suppose that this husband, soon after his escape, had learned that his wife had been sold away, and that such inquiries as '
        'he could make brought no information of her whereabouts. Suppose that he was young, and she much older than he; that he was '
        'light, and she was black; that their marriage was a slave marriage, and legally binding only if they chose to make it so '
        'after the war. Suppose, too, that he made his way to the North, as some of us have done, and there, where he had larger '
        'opportunities, had improved them, and had in the course of all these years grown to be as different from the ignorant boy who '
        'ran away from fear of slavery as the day is from the night. Suppose, even, that he had qualified himself, by industry, by '
        'thrift, and by study, to win the friendship and be considered worthy the society of such people as these I see around me '
        'to-night, gracing my board and filling my heart with gladness; for I am old enough to remember the day when such a gathering '
        'would not have been possible in this land. Suppose, too, that, as the years went by, this man’s memory of the past grew more '
        'and more indistinct, until at last it was rarely, except in his dreams, that any image of this bygone period rose before his '
        'mind. And then suppose that accident should bring to his knowledge the fact that the wife of his youth, the wife he had left '
        'behind him,—not one who had walked by his side and kept pace with him in his upward struggle, but one upon whom advancing '
        'years and a laborious life had set their mark,—was alive and seeking him, but that he was absolutely safe from recognition or '
        'discovery, unless he chose to reveal himself. My friends, what would the man do? I will presume that he was one who loved '
        'honor, and tried to deal justly with all men. I will even carry the case further, and suppose that perhaps he had set his '
        'heart upon another, whom he had hoped to call his own. What would he do, or rather what ought he to do, in such a crisis of a '
        'lifetime?\n'
        '\n'
        '“It seemed to me that he might hesitate, and I imagined that I was an old friend, a near friend, and that he had come to me '
        'for advice; and I argued the case with him. I tried to discuss it impartially. After we had looked upon the matter from every '
        'point of view, I said to him, in words that we all know:—\n'
        '\n'
        '“‘This above all: to thine own self be true,\n'
        'And it must follow, as the night the day,\n'
        'Thou canst not then be false to any man.’\n'
        '\n'
        '“Then, finally, I put the question to him, ‘Shall you acknowledge her?’\n'
        '\n'
        '“And now, ladies and gentlemen, friends and companions, I ask you, what should he have done?”\n'
        '\n'
        'There was something in Mr. Ryder’s voice that stirred the hearts of those who sat around him. It suggested more than mere '
        'sympathy with an imaginary situation; it seemed rather in the nature of a personal appeal. It was observed, too, that his '
        'look rested more especially upon Mrs. Dixon, with a mingled expression of renunciation and inquiry.\n'
        '\n'
        'She had listened, with parted lips and streaming eyes. She was the first to speak: “He should have acknowledged her.”\n'
        '\n'
        '“Yes,” they all echoed, “he should have acknowledged her.”\n'
        '\n'
        '“My friends and companions,” responded Mr. Ryder, “I thank you, one and all. It is the answer I expected, for I knew your '
        'hearts.”\n'
        '\n'
        'He turned and walked toward the closed door of an adjoining room, while every eye followed him in wondering curiosity. He '
        'came back in a moment, leading by the hand his visitor of the afternoon, who stood startled and trembling at the sudden '
        'plunge into this scene of brilliant gayety. She was neatly dressed in gray, and wore the white cap of an elderly woman.\n'
        '\n'
        '“Ladies and gentlemen,” he said, “this is the woman, and I am the man, whose story I have told you. Permit me to introduce to '
        'you the wife of my youth.”'
    ),
    # North of Boston (3026). The first word is in capitals in the edition.
    'woodpile': (
        'Out walking in the frozen swamp one grey day\n'
        'I paused and said, “I will turn back from here.\n'
        'No, I will go on farther—and we shall see.”\n'
        'The hard snow held me, save where now and then\n'
        'One foot went down. The view was all in lines\n'
        'Straight up and down of tall slim trees\n'
        'Too much alike to mark or name a place by\n'
        'So as to say for certain I was here\n'
        'Or somewhere else: I was just far from home.\n'
        'A small bird flew before me. He was careful\n'
        'To put a tree between us when he lighted,\n'
        'And say no word to tell me who he was\n'
        'Who was so foolish as to think what he thought.\n'
        'He thought that I was after him for a feather—\n'
        'The white one in his tail; like one who takes\n'
        'Everything said as personal to himself.\n'
        'One flight out sideways would have undeceived him.\n'
        'And then there was a pile of wood for which\n'
        'I forgot him and let his little fear\n'
        'Carry him off the way I might have gone,\n'
        'Without so much as wishing him good-night.\n'
        'He went behind it to make his last stand.\n'
        'It was a cord of maple, cut and split\n'
        'And piled—and measured, four by four by eight.\n'
        'And not another like it could I see.\n'
        'No runner tracks in this year’s snow looped near it.\n'
        'And it was older sure than this year’s cutting,\n'
        'Or even last year’s or the year’s before.\n'
        'The wood was grey and the bark warping off it\n'
        'And the pile somewhat sunken. Clematis\n'
        'Had wound strings round and round it like a bundle.\n'
        'What held it though on one side was a tree\n'
        'Still growing, and on one a stake and prop,\n'
        'These latter about to fall. I thought that only\n'
        'Someone who lived in turning to fresh tasks\n'
        'Could so forget his handiwork on which\n'
        'He spent himself, the labour of his axe,\n'
        'And leave it there far from a useful fireplace\n'
        'To warm the frozen swamp as best it could\n'
        'With the slow smokeless burning of decay.'
    ),
}


def _passage(title, body, note=""):
    return {"type": "passage", "title": title, "text": body + (f"\n\n{note}" if note else "")}


def _figure(spec):
    return {"type": "figure", "figure": spec}


def _code(title, *lines):
    return {"type": "code", "title": title, "text": "\n".join(lines)}


def _set(title, *parts):
    return {"type": "set", "title": title, "parts": list(parts)}


def _essay(prompt, thesis, evidence, sophistication, answer):
    """One part worth 6 points: thesis 1, evidence and commentary 4, sophistication 1.

    ``evidence`` holds four rows that build on one another, so a student counts up until a
    row is not met."""
    assert len(evidence) == 4
    rows = [f"Thesis. {thesis}"]
    rows += [f"Evidence and commentary, point {n} of 4. {row}" for n, row in enumerate(evidence, 1)]
    rows.append(f"Sophistication. {sophistication}")
    return [{"label": "A", "prompt": prompt, "rubric": [{"points": 1, "text": r} for r in rows], "answer": "\n\n".join(answer)}]


COUNT_UP = "The four evidence points build on one another: stop at the first one the essay does not earn."


# --------------------------------------------------------------------------- AP English Language

FOOT_COUNT = {"Mill St": [85, 40, 15, 20, 110], "Orchard St": [30, 8, 2, 2, 25]}
HOURS = ["9–11", "11–1", "1–3", "3–5", "5–7"]


def _lamp(cx, name, where, rays):
    """One streetlight of the leaflet: a pole, a lamp and an arrow for each way the light goes."""
    x, y = cx, 78
    out = [fg.segment((cx, 160), (x, y), color="ink", line_width=2)]
    out += [fg.arrow((x + 11 * dx, y + 11 * dy), (x + 38 * dx, y + 38 * dy), color="accent") for dx, dy in rays]
    out += [fg.circle(x, y, 8, fill="amber", stroke="ink"),
            fg.text(cx, 176, name, size="s", weight="bold"), fg.text(cx, 194, where, size="xs")]
    return out


_D = 0.7
LEAFLET = fg.diagram(
    [fg.text(150, 14, "NIGHT SKY", size="xs", color="muted"), fg.segment((8, 160), (292, 160), color="ink", line_width=2)]
    + _lamp(50, "Globe", "every direction", [(0, -1), (-_D, -_D), (_D, -_D), (-1, 0), (1, 0), (-_D, _D), (_D, _D)])
    + _lamp(150, "Open sides", "sideways, down", [(-1, 0), (1, 0), (-_D, _D), (_D, _D)])
    + _lamp(250, "Shielded", "down only", [(-_D, _D), (_D, _D)]),
    height=206, caption="Source F: “Where Does the Light Go?” Leaflet, Alder Falls Night Sky Club",
    alt="Three streetlights on poles, side by side, with arrows showing where the light of each one goes. The globe lamp sends light up into the night sky, out to both sides and down to the ground. The lamp with open sides sends light out to both sides and down, but not up. The shielded lamp sends light only down to the ground.")

STREETLIGHTS = _set(
    "Streetlights late at night: six sources",
    _passage("Source A: Stevenson",
             TEXTS["stevenson_a"] + "\n\n. . .\n\n" + TEXTS["stevenson_b"],
             "Two excerpts from Robert Louis Stevenson, “A Plea for Gas Lamps,” in Virginibus Puerisque and Other Papers, 1881. Gas streetlamps "
             "were lit one at a time by lamplighters on foot; electric lamps had just been tried in London and Paris. “Evenfall” is nightfall, and "
             "“levin” is lightning."),
    _passage("Source B: Okafor",
             "The council asked what we would save by dimming the streetlights late at night. The honest answer is some money, though less than "
             "people expect.\n\nWe own 1,240 streetlights. Since the change to LED lamps, each one draws 60 watts, and a lamp burns about 4,100 "
             "hours a year. That comes to roughly 305,000 kilowatt-hours, or about $45,800 at the 15 cents we now pay. If every lamp ran at half "
             "power from 11 p.m. to 5 a.m., we would use about 81,000 fewer kilowatt-hours and save about $12,200 a year. Fitting the dimmers would "
             "cost about $50 a lamp, or $62,000, so they would take a little over five years to pay for themselves.\n\nI also looked for evidence "
             "on safety. One large study followed 62 local authorities in England and Wales as lamps were dimmed, switched off for all or part of "
             "the night, or changed to white light. It found no evidence that collisions at night went up, and little evidence of harm from crime. "
             "I would be careful with that. British streets are not ours, and an average over 62 places can hide a street where things got "
             "worse.\n\nMy recommendation is a one-year trial in the residential districts, leaving Mill Street and the blocks around the hospital "
             "alone. Residents would have a number to call, and any lamp could be put back to full power within a day.",
             "Memorandum from Ruth Okafor, town manager, to the Alder Falls Town Council. Written for this practice task; the town and its figures "
             "are invented, and the British study is real."),
    _figure(fg.bar_chart("Source C: People on foot, average weeknight, two streets in Alder Falls", "Two-hour period, 9 p.m. to 7 a.m.",
                            "People", HOURS, list(FOOT_COUNT.items()), y=(0, 120, 20), show_values=True)),
    _passage("Source D: Whitlock",
             "My shift at the hospital ends at 11:30. The bus lets me off at Mill and Orchard at five to midnight, and from there I walk nine "
             "minutes. I can tell you which lamp on Orchard Street has been out since August, because I cross the road to stay clear of the stretch "
             "under it.\n\nPeople who want the lights turned down like to say that late at night nobody is out. I have heard it at two council "
             "meetings, both held at seven in the evening. Somebody is out. We clean the offices, we stock the supermarket, we sit with your mother "
             "when she can’t sleep.\n\nThere is evidence on our side. In 2016 New York City put temporary lighting towers into about forty public "
             "housing developments, picked at random from a list of eighty with high crime. The researchers who studied the results reported that "
             "serious outdoor crime at night fell by at least 36 percent. I know a lighting tower is not a streetlamp and Alder Falls is not New "
             "York. It was still a fair test, and it came out the way anyone who walks home at midnight would have guessed.\n\nI don’t need the "
             "town lit like a stadium. I like the stars too, and I see more of them than most of the council does. But the town should not save "
             "twelve thousand dollars by taking it out of my walk. Dim the streets where everyone is asleep, if you must. Ask us first which ones "
             "those are.",
             "Dana Whitlock, hospital aide, “The Walk from the Bus,” a letter to the Alder Falls Courier. Written for this practice task; the "
             "writer is invented, and the New York study is real."),
    _passage("Source E: Marsh",
             "Every September, New York marks the anniversary of the 2001 attacks with two columns of light that can be seen for miles. Many birds "
             "migrate at night, and the beams stand in the path of thousands of them. Scientists who tracked the birds by radar over seven of those "
             "nights, between 2008 and 2016, estimated that about 1.1 million were affected. The birds slowed, circled and called out. When the "
             "lights were switched off, they went back to normal flight within minutes.\n\nNothing in Alder Falls is that bright. But I have banded "
             "birds here for nineteen years, and I have also stood in the field behind the middle school on June evenings with a clicker, counting "
             "fireflies. On ten nights in 2018 I averaged 46 flashes a minute. The school put up two all-night lamps the next spring. On ten nights "
             "in 2023 I averaged 11. One field and one person with a clicker is not a study, and it was a dry spring. I would like somebody to do "
             "the study.\n\nWhat stays with me about the New York work is how quickly the harm stopped. Clean up a river and you may wait decades "
             "for the fish. Here somebody threw a switch. If the council will not dim the lamps all year, I would settle for September and the "
             "first half of October, after midnight, when the thrushes come through.",
             "Theo Marsh, “What the Light Does,” in the newsletter of the Alder Valley Nature Club. Written for this practice task; the writer and "
             "the firefly count are invented, and the New York research is real."),
    _figure(LEAFLET),
)

SYNTHESIS = {
    "id": "synthesis-streetlights", "kind": "Synthesis", "title": "Streetlights Late at Night", "minutes": 55, "skill": "lang_evidence",
    "directions": "Spend about 15 minutes reading the six sources and planning, then about 40 minutes writing. On the exam a 15-minute reading period opens the free-response section. Cite sources in parentheses as Source A, Source B and so on, or by the name in the source’s title.",
    "stimulus": STREETLIGHTS,
    "parts": _essay(
        "Most towns keep every streetlight burning from dusk to dawn. Some have begun to dim or switch off lamps in the small hours, to save money, "
        "to protect wildlife or to bring back the stars. Others answer that people who are out at night need the light.\n\nRead the six sources, "
        "including the note that introduces each one. Then write an essay that draws together material from at least three of them and develops "
        "your own position on the extent to which towns should reduce street lighting late at night.\n\nIn your essay, take a position that can be "
        "defended, support it with evidence from at least three sources and cite them, explain how the evidence supports your reasoning, and write "
        "in clear, correct English.",
        "The essay takes a position on how far towns should reduce lighting late at night, one that a reader could argue with. Accept a position "
        "with conditions (“yes, but only on streets where . . .”). Do not accept a sentence that only says there are good points on both sides, or "
        "one that restates the question.",
        ["The essay uses at least two of the sources, even if it mostly reports what they say.",
         "The essay uses at least three sources, some of the evidence is specific (a figure, a phrase, a detail of the chart or the leaflet), and "
         "it explains how at least part of that evidence bears on the position, even if the explanation is thin or the order of ideas is loose.",
         "Every main claim has specific evidence behind it, from at least three sources in all, and the claims follow one from another. Some of the "
         "evidence is explained and some is left to speak for itself.",
         "The explaining is consistent: after each piece of evidence the essay says what it shows and why that matters to the position. A source "
         "used against the position is answered and not just mentioned."],
        "The essay does something more demanding than defend one side, and keeps it up. Examples: it explains why the British and the New York "
        "studies can both be right; it weighs what the chart can and cannot show; it follows the position into its costs or limits. Do not accept "
        "one sentence about “society today,” or long words in place of thought.",
        ["Dana Whitlock has twice heard the Alder Falls council told that nobody is out late at night. Both meetings, Whitlock notes, were “held at "
         "seven in the evening” (Source D). The joke points to what is wrong with most arguments about streetlights, which treat the night as one "
         "dark block and the town as one place. Towns should cut back their lighting in the small hours, because much of it serves no one and some "
         "of it does harm, but they should do it street by street and hour by hour, starting with a count of who is there.",
         "The case for cutting back is a case against waste, though not mainly wasted money. The town manager, Ruth Okafor, estimates that dimming "
         "every lamp from 11 p.m. to 5 a.m. would save about $12,200 a year, and only after the dimmers had spent five years paying for themselves "
         "(Source B). It is harder to shrug at what the light is doing in the meantime. On Orchard Street an average night brings 2 people on foot "
         "between 1 and 3 a.m. and 2 more between 3 and 5 (Source C), so for four hours the lamps burn at full power for four walkers. They burn "
         "for other creatures as well. Theo Marsh describes the September light columns in New York, which affected about 1.1 million birds over "
         "seven nights, and reports that the birds recovered “within minutes” of the beams going dark (Source E). A streetlamp is not a "
         "searchlight, and Marsh’s firefly count comes from a single field. Even so, the speed of that recovery matters. Damage that stops when a "
         "switch is thrown is damage a town chooses again every evening.",
         "The strongest objection is safety. Okafor cites a study of 62 local authorities in England and Wales that found little evidence of harm "
         "when lamps were dimmed or turned off (Source B). Whitlock answers with New York, where serious outdoor crime at night fell by at least 36 "
         "percent after lighting towers went into housing developments with high crime (Source D). The two findings seem to cancel each other, but "
         "they answer different questions. One asks what happens when ordinary places, averaged together, lose some light. The other asks what "
         "happens when places already known to be dangerous gain a great deal of it. Both can be true, and if they are, no single rule for a whole "
         "town can be right. Okafor sees this too, warning that an average “can hide a street where things got worse.”",
         "That is why the count has to come before the dimmer. Between 11 p.m. and 1 a.m., Mill Street had 40 people on foot and Orchard Street had "
         "8 (Source C). The numbers alone would put Orchard Street on the list to go dim at eleven. Yet one of those 8 could be Whitlock, who steps "
         "off the bus at five to midnight and walks home along it. A fair plan would keep Orchard Street bright until the last bus has emptied and "
         "dim it at one, when the count falls to 2. It would also replace globe lamps with the shielded kind in the Night Sky Club’s leaflet, which "
         "send their light to the pavement and not into the sky (Source F). Then even a lamp left on for one person would do less harm to "
         "everything else.",
         "Stevenson, writing when electric light was new, dreaded having to walk “in the glare of permanent lightning” (Source A). His complaint "
         "was partly about beauty, but the word that has lasted is “permanent.” The gas lamps he loved were lit by someone who came up the street "
         "each evening. A dimmer can bring some of that attention back. It can also be set once and forgotten, which would be the old mistake at "
         "half the brightness. So the count should be taken again whenever the bus schedule or the hospital’s shifts change, and the people counted "
         "should be asked as well. Whitlock’s request is a small one: before the council dims the streets where everyone is asleep, “ask us first "
         "which ones those are.”"]),
    "tips": ["Lead each paragraph with your own claim and bring the sources in to support it. A paragraph per source turns into a summary.",
             "Read the chart for something the articles do not say, and say what it leaves out.",
             COUNT_UP],
}

LINCOLN = {
    "id": "rhetoric-lincoln-conkling", "kind": "Rhetorical Analysis", "title": "Lincoln’s Letter to James C. Conkling", "minutes": 40,
    "skill": "lang_style",
    "stimulus": _passage(
        "Abraham Lincoln, letter to James C. Conkling, August 26, 1863", TEXTS["lincoln"],
        "From The Papers and Writings of Abraham Lincoln (Project Gutenberg edition). The language is that of 1863. “The Father of Waters” is the "
        "Mississippi River, whose last Confederate strongholds had fallen in July; “Empire” and “Keystone” are New York and Pennsylvania; “Uncle "
        "Sam’s web-feet” are the sailors of the Union navy."),
    "parts": _essay(
        "In the summer of 1863, supporters of the Union invited President Abraham Lincoln to a mass meeting in Springfield, Illinois, his home "
        "town. He could not leave Washington, so he sent a letter to his friend James C. Conkling to be read aloud to the crowd on September 3. In "
        "the passage below, Lincoln speaks to Northerners who want the war won but object to the Emancipation Proclamation, which he had issued on "
        "January 1, and to the enlistment of Black soldiers.\n\nRead the passage carefully. Write an essay that analyzes the rhetorical choices "
        "Lincoln makes to defend emancipation to these critics.\n\nIn your essay, state a thesis about his choices, support it with specific "
        "evidence from the passage, explain how that evidence supports your reasoning, show that you understand the situation in which he was "
        "writing, and write in clear, correct English.",
        "The essay makes a claim about how Lincoln’s choices serve his defense of emancipation. It need not list devices. Do not accept a summary "
        "of his opinions, or a sentence saying only that he “uses many rhetorical strategies.”",
        ["The essay refers to the passage, even if mostly in general terms or by retelling what Lincoln says.",
         "Some references are specific (quoted words, a described sentence or shift), and the essay explains how at least one of them works on the "
         "audience, even if the links between ideas are weak.",
         "Every main claim has specific evidence, the claims form a line of reasoning, and the essay explains how at least one rhetorical choice, "
         "such as the direct questions to “you,” helps Lincoln’s purpose.",
         "The essay explains consistently, and it shows how several choices work, for instance the either-or argument, the borrowed authority of "
         "the generals, the questions, the change of tone at “The signs look better,” and the contrast in the last paragraph."],
        "The essay keeps hold of something complicated. Examples: the strain between emancipation as a tool of war and as a promise owed; the two "
        "audiences, the critics addressed as “you” and the friendly crowd hearing the letter; how the end of the passage changes the meaning of its "
        "beginning. Do not accept a stray remark about Lincoln’s greatness.",
        ["The critics Lincoln addresses in this letter have in effect made an offer: drop emancipation, and we will support the war. Lincoln cannot "
         "win them by praising freedom, since freedom is what they object to. So he begins on the one ground they accept, the saving of the Union, "
         "and argues there with a lawyer’s patience. Only when they have been brought to see that the Union needs Black soldiers does he change the "
         "question, from what those soldiers are worth to the war to what the critics themselves will be worth when it is over.",
         "He starts by making their demand look useless before he says a word about whether it is right. The proclamation “either is valid or is "
         "not valid.” If invalid, “it needs no retraction”; if valid, it can no more be withdrawn “than the dead can be brought to life.” The two "
         "short conditions shut both exits, and the comparison makes retraction sound less like a policy than like a superstition. He then calls "
         "witnesses his opponents cannot wave away: commanders “who have never had any affinity with what is called ‘Abolitionism,’” and who hold "
         "their views “purely as military opinions.” Lincoln could have said that he himself believed in Black troops. He quotes generals because a "
         "hostile listener has no grounds for suspecting them of sentiment.",
         "In the fourth paragraph the reasoning becomes a confrontation. “You say that you will not fight to free negroes. Some of them seem "
         "willing to fight for you; but no matter.” The clause “but no matter” pretends to let the point drop, which guarantees that it is noticed. "
         "Then come the questions: “Do you think differently?” “Does it appear otherwise to you?” Read slowly to a crowd, each leaves a silence in "
         "which no sensible reply is available, and the critic’s own silence becomes a kind of consent. Under cover of this practical talk, Lincoln "
         "slips in a larger claim. Black Americans, he says, “like other people, act upon motives.” The three words “like other people” look like a "
         "passing remark, but the argument that follows depends on them. People who act on motives can be promised things, and people who are "
         "promised things can be wronged. “And the promise, being made, must be kept.” Until now “must” has belonged to logic. Here it belongs to "
         "honor.",
         "Having made that turn, Lincoln stops arguing and starts giving thanks. “The signs look better” is as plain as a remark about the weather, "
         "and what follows is almost playful, with the Mississippi flowing “unvexed to the sea” and sailors leaving tracks “wherever the ground was "
         "a little damp.” The good humor suits a friendly crowd in his home town, but it is doing work. Among the states and regions he thanks is "
         "the South “in more colors than one,” whose share was “jotted down in black and white.” Black soldiers are not defended in this paragraph. "
         "They are simply on the list, between New Jersey and the navy, and “let none be slighted” makes leaving them off an act of bad manners as "
         "well as bad history.",
         "The last paragraph calls in the debt. Lincoln imagines peace, and then imagines remembering. Black veterans will recall the “silent "
         "tongue, and clinched teeth, and steady eye, and well-poised bayonet” with which they helped; some white men will be “unable to forget” "
         "the “malignant heart and deceitful speech” with which they hindered. The first list is all body and discipline, the second all talk, and "
         "a “silent tongue” shames the men who have been doing the talking. A president who had said that he issued the proclamation “on purpose to "
         "aid you in saving the Union” might seem to value freedom only as a weapon. This ending will not let the letter rest there. It also stops "
         "just short of condemning anyone, since “I fear there will be some” leaves a listener in Springfield time to decide which memory he would "
         "like to have."]),
    "tips": ["Say what a choice does to these particular listeners. “This engages the audience” could be written about any speech.",
             "Follow the passage as it changes. Noticing where the tone turns, and asking why there, gives an essay its order.",
             COUNT_UP],
}

ARGUMENT = {
    "id": "argument-overlook", "kind": "Argument", "title": "Knowing What to Overlook", "minutes": 40, "skill": "lang_reasoning",
    "parts": _essay(
        "In The Principles of Psychology (1890), the American philosopher and psychologist William James wrote that “the art of being wise is the "
        "art of knowing what to overlook.”\n\nWrite an essay that argues your own position on the extent to which James’s claim is valid.\n\nIn "
        "your essay, take a position that can be defended, support it with specific evidence from your reading, experience or observation, explain "
        "how the evidence supports your reasoning, and write in clear, correct English.",
        "The essay takes a position on how far James is right. Agreement, disagreement and a position with limits can all earn the point. Do not "
        "accept a paraphrase of James, or a sentence saying that overlooking things “can be good and bad.”",
        ["The essay offers some evidence, even if it is general (“athletes often . . .”) or is told without being connected to the claim.",
         "Some of the evidence is specific (a named event, a book, a scene from the writer’s own life), and the essay explains how at least part of "
         "it supports the position, even if the reasoning has gaps.",
         "Every main claim rests on specific evidence, and the claims lead one to another. Some of the evidence is explained fully and some is not.",
         "The essay explains consistently how each example supports its claim, and the examples do different jobs. An essay with one example "
         "examined closely can earn this point; so can one with three."],
        "The essay complicates James’s idea and holds on to the complication. Examples: it separates overlooking from failing to look; it asks who "
        "pays when something is overlooked; it finds the limit of its own best example. Do not accept a hedge (“some may disagree”) that leads "
        "nowhere.",
        ["The first soccer match I refereed was for nine-year-olds, and I nearly ruined it. I had studied the rules, I saw every trip and handball, "
         "and I blew the whistle for all of them. By halftime the players had stopped running, because running only led to standing still. An older "
         "referee, who had been watching from the fence, told me that I was seeing the fouls and missing the game. William James would have agreed. "
         "But what that referee went on to teach me also shows what his sentence leaves out. Knowing what to overlook is wise only when it comes "
         "after looking, and when the person doing it is ready to look again.",
         "What I had forgotten was advantage. Under the laws of soccer, the referee lets play go on after a foul if the team that was fouled will "
         "benefit from it. A defender clips a striker, the striker stumbles and keeps the ball, and a whistle would only rescue the defender. Here "
         "James is exactly right: the referee who sees the foul and lets it go knows more than the one who punishes everything. The same law, "
         "however, says that if the benefit does not arrive within a few seconds, the referee goes back and gives the free kick. The foul was never "
         "forgotten. It was held for a moment, by someone still watching, in the interest of the person it was done to.",
         "Take away the watching and the same habit turns into something else. In November 1981, after the second flight of the space shuttle, "
         "engineers found that hot gas had eaten into one of the rubber O-rings sealing a booster rocket. The shuttle came home safely, and so did "
         "later flights with the same damage. Each safe landing made the erosion easier to accept. In January 1986 the seals in one of Challenger’s "
         "boosters failed, and seven people died. The physicist Richard Feynman, who served on the commission that investigated, wrote that “the "
         "phenomenon of accepting for flight, seals that had shown erosion and blow-by in previous flights, is very clear,” and added that “when "
         "playing Russian roulette the fact that the first shot got off safely is little comfort for the next.” The people who accepted the damage "
         "had seen it, studied it and decided that it could be lived with, which must have felt like wisdom.",
         "It would be easy to answer that James meant small things, and that a damaged seal is not small. But nobody is handed a list with the "
         "small things marked. The erosion looked minor to people who knew a great deal, precisely because nothing had yet come of it. What "
         "separates them from the good referee is what they did next. The referee sets a limit in advance, a few seconds, after which the "
         "overlooked thing comes back. At NASA the limit seems to have moved each time it was reached. There is also the matter of who pays. When a "
         "referee plays advantage, the fouled team gains by it. When a flaw is overlooked for the sake of a schedule, the gain goes to one group "
         "and the risk to another.",
         "My mother, who teaches English to adults, practices James’s art better than anyone I know. When a beginner hands in a page with thirty "
         "mistakes, she marks the verbs and nothing else, because a page covered in red teaches a student only to write less. For years I took this "
         "for kindness. Then I found the notebook in which she copies down what she did not mark, name by name, so that articles can have their "
         "turn in March. The notebook shows a teacher who overlooks nothing and chooses her moment.",
         "So I would keep James’s sentence and add a condition to it. We do have to let most things go; a mind that stopped for everything would be "
         "my first half, all whistle and no game. But the wisdom is not in the letting go, which is easy, and which tired or frightened people do "
         "every day. It is in having seen the thing clearly first, and in knowing what would make you go back for it."]),
    "tips": ["Choose evidence you know in detail. Two examples you can explain beat four you can only name.",
             "Look for the case that does not fit James’s claim, and use it to make your position more exact.",
             COUNT_UP],
}

STANTON = {
    "id": "rhetoric-stanton-solitude", "kind": "Rhetorical Analysis", "title": "Stanton’s “The Solitude of Self”", "minutes": 40,
    "skill": "lang_situation",
    "stimulus": _passage(
        "Elizabeth Cady Stanton, “The Solitude of Self,” 1892", TEXTS["stanton"],
        "From The History of Woman Suffrage, volume IV, edited by Susan B. Anthony and Ida Husted Harper, 1902. That volume prints the speech in "
        "part; the rows of dots mark places where its editors left words out. “Woman Friday” plays on Friday, the companion of the castaway in "
        "Daniel Defoe’s novel Robinson Crusoe. Herbert Spencer, Frederick Harrison and Grant Allen were British writers of the day."),
    "parts": _essay(
        "In 1892 Elizabeth Cady Stanton, who had worked for women’s rights for more than forty years, spoke in Washington to committees of the "
        "United States Congress. Women could not then vote in national elections in most states, and the usual case for the vote had been made to "
        "Congress many times. The passage below is from the address she gave instead.\n\nRead the passage carefully. Write an essay that analyzes "
        "the rhetorical choices Stanton makes to convey her argument that women are entitled to equal rights.\n\nIn your essay, state a thesis "
        "about her choices, support it with specific evidence from the passage, explain how that evidence supports your reasoning, show that you "
        "understand the situation in which she was speaking, and write in clear, correct English.",
        "The essay makes a claim about how Stanton’s choices advance her argument to these lawmakers. Do not accept a summary of the speech, or a "
        "list of devices with no claim about what they do.",
        ["The essay refers to the passage, even if mostly in general terms or by retelling its points.",
         "Some references are specific (quoted words, the numbered order, a comparison), and the essay explains how at least one of them serves the "
         "argument, even if the links between ideas are weak.",
         "Every main claim has specific evidence, the claims form a line of reasoning, and the essay explains how at least one rhetorical choice, "
         "such as putting “mother, wife, sister, daughter” last, helps Stanton’s purpose.",
         "The essay explains consistently, and it shows how several choices work, for instance the ranking of roles, the test of applying the same "
         "reasoning to men, the long sentences that hold back their main point, and the comparisons to bodily injury."],
        "The essay keeps hold of something complicated. Examples: a plea for shared political power that rests on loneliness; the move from cool "
        "definition to violent images and what it asks of the men listening; the risk of telling lawmakers that they protect no one. Do not accept "
        "a stray remark that Stanton was ahead of her time.",
        ["By 1892 the members of a congressional committee could probably have recited the case for woman suffrage themselves. Stanton gives them "
         "something they are less ready for. She hardly mentions what women would do for the country with the vote. She asks her listeners to "
         "picture each woman as a person finally alone, and she builds the speech so that every privilege men claim for themselves follows from "
         "that solitude and every denial of it looks like a wound.",
         "Her first choice is one of order. She numbers her points, as a lawyer might for a committee of lawmakers, but the ranking is a surprise. "
         "A woman is to be considered “first” as an individual, “the arbiter of her own destiny,” then as a citizen, then “as a woman,” and only "
         "“fourthly” as “mother, wife, sister, daughter.” Most talk of woman’s place in that period began where Stanton ends. By putting family "
         "last and calling it “incidental,” she makes the usual starting point look like an afterthought. The figure of “an imaginary Robinson "
         "Crusoe” helps, because a castaway has no household to be defined by. A person on an island needs “all her faculties,” and nobody would "
         "think of asking whose wife she was.",
         "She then turns the committee’s habits of thought on the committee. Writers on woman’s sphere, she says, subordinate her rights “as an "
         "individual, as a citizen, as a woman” to her family duties. The next sentence repeats the pattern with one word changed: we do not decide "
         "a man’s rights “as an individual, as a citizen, as a man, by his duties as a father, a husband, a brother or a son.” The matched phrasing "
         "does the arguing. Every man in the room was somebody’s son, and none had been asked to give up a vote on that account. She lets them hear "
         "how strange their own rule sounds when it is applied to them, and closes the case in four words: “Just so with woman.”",
         "When she comes to her central idea, she makes the committee wait for it. “The strongest reason for giving woman all the opportunities for "
         "higher education” opens a sentence that runs on through mind and body, thought and action, “bondage” and “fear” before its main verb "
         "arrives: the reason “is the solitude and personal responsibility of her own individual life.” The listener expects a public reason, such "
         "as the good of the nation. What comes is private and rather bleak. The next sentence is built the same way and ends on very plain words: "
         "“as an individual, she must rely on herself.” The delay makes that solitude feel less like an opinion than like something that was there "
         "all along, underneath the list.",
         "Only then does Stanton let the language turn violent. To hinder a woman’s education “is like putting out the eyes”; to deny her property "
         "“is like cutting off the hands.” These comparisons depend on the solitude already established. If a woman were always looked after, the "
         "loss of a right might be an inconvenience. If she must rely on herself, it is a maiming. The story from Titus Andronicus makes the point "
         "crueler, since the men who cut off the daughter’s hands then tell her to “go call for water and wash her hands.” Stanton reads it as a "
         "portrait of women who are “robbed” and “handicapped” and yet “compelled” to fight their own battles. In 1892 the men who believed they "
         "protected women were the men with power to say no, and the image quietly casts them as the attackers.",
         "That was a risk, because these were the men whose help she needed. It may be why the speech starts so coolly, with definitions a "
         "committee could nod at, and reaches its worst picture only after they have agreed to the premises. There is a further tension in the "
         "choice. A vote is something people do together, and Stanton asks for it in the name of being alone. If no one else can finally stand in a "
         "woman’s place, then no one else can speak for her in the making of laws, and the loneliest fact about her becomes her claim to a public "
         "voice."]),
    "tips": ["Name what a choice does before you name the device. “She puts family fourth” is worth more than “she uses enumeration.”",
             "Think about who was in the room and what they expected to hear.",
             COUNT_UP],
}

# --------------------------------------------------------------------------- AP English Literature

WOODPILE = {
    "id": "poetry-wood-pile", "kind": "Poetry Analysis", "title": "Robert Frost, “The Wood-pile”", "minutes": 40, "skill": "lit_poem_meaning",
    "stimulus": _passage(
        "Robert Frost, “The Wood-pile”", TEXTS["woodpile"],
        "From North of Boston, 1914. “Clematis” is a climbing vine. A cord of wood is a stack four feet wide, four feet high and eight feet long."),
    "parts": _essay(
        "In Robert Frost’s poem “The Wood-pile,” published in 1914, a speaker walking through a frozen swamp comes upon a stack of cut wood that "
        "someone has left behind.\n\nRead the poem carefully. Write an essay that analyzes how Frost uses poetic elements and techniques to convey "
        "the speaker’s complex response to what he finds on his walk.\n\nIn your essay, state a thesis that offers an interpretation of the poem, "
        "support it with specific evidence from the text, explain how that evidence supports your reasoning, and write in clear, correct English.",
        "The essay offers an interpretation of the speaker’s response that a reader could dispute, such as what the wood-pile gives him that the "
        "trees and the bird did not. Do not accept a retelling of the walk, or a sentence saying only that Frost uses imagery to show complex "
        "feelings.",
        ["The essay refers to the poem, even if mostly by telling what happens in it.",
         "Some references are specific (quoted words or a described image), and the essay explains how at least one of them supports the "
         "interpretation, even if the links between ideas are weak.",
         "Every main claim has specific evidence, the claims form a line of reasoning, and the essay explains how at least one element of the poem, "
         "such as the comic portrait of the bird, contributes to its meaning.",
         "The essay explains consistently, and it shows how several elements work, for instance the featureless setting, the bird, the exact "
         "measurements, the contrast of tree and stake, and the sound and paradox of the last line."],
        "The essay keeps two sides of the speaker’s response in view and shows how they depend on each other: waste and generosity, loneliness and "
        "company, amusement and envy. A reading of the final line that finds more than one feeling in it can earn the point if it grows out of the "
        "whole essay.",
        ["The speaker of Frost’s “The Wood-pile” goes into a swamp where nothing will tell him where he is, and he spends most of the poem trying "
         "to read things that have no message for him. The abandoned wood is the first object that answers, because it still bears the marks of a "
         "person’s care. What it tells him is unsettling. Someone worked hard and well and then walked away, and the speaker, who cannot decide "
         "whether this is a waste or a kind of freedom, ends by finding in the rotting wood a use that nobody intended.",
         "At first the walk offers him nothing to hold on to. He speaks to himself in two flat contradictory statements, “I will turn back from "
         "here” and “No, I will go on farther,” and gives no reason for either. The trees are “too much alike to mark or name a place by,” and the "
         "poem’s plain unrhymed lines go forward much as he does, a step at a time without a landmark. He knows only that he is “just far from "
         "home.” The word “just” measures his position by the single place he is not.",
         "What moves is a small bird, and the speaker’s portrait of it is partly a joke at his own expense. The bird keeps a tree between them, "
         "sure that the man is after his tail feather, “like one who takes / Everything said as personal to himself.” The speaker is amused by a "
         "creature that thinks the whole scene is about him. Yet the line about being “so foolish as to think what he thought” does not say clearly "
         "who the fool is, and it fits the speaker too, since he claims to know a bird’s mind on very little evidence. When he sees the wood, he "
         "forgets the bird and lets fear carry it off “the way I might have gone.” He too might have gone on fluttering from one private worry to "
         "the next, had he not found something that was not about him at all.",
         "The wood-pile changes the way he talks. He can suddenly be exact: the wood is maple, “cut and split / And piled—and measured, four by "
         "four by eight.” The run of verbs replays the labor in order, and the dash before “measured” sounds like respect for someone who took the "
         "last bit of trouble. “And not another like it could I see” makes the pile the very landmark he had been missing. But the evidence of care "
         "is also evidence of time. The bark is “warping off,” no tracks lead to it, and clematis has wound round it “like a bundle,” a parcel "
         "nobody will collect. A tree “still growing” holds up one side, and the stake and prop on the other are “about to fall.”",
         "So the speaker has to imagine the maker, and his guess is generous. Only someone “who lived in turning to fresh tasks,” he decides, could "
         "forget work “on which / He spent himself.” The word “spent” admits the cost, and a reader may hear envy in the phrase as well as "
         "reproach. This walker, who could not settle on whether to turn back, has met the trace of a person so sure of the next task that he could "
         "leave a finished one in the woods. It is only a guess, no better founded than the bird’s guess about the feather.",
         "The last two lines hold both feelings at once. The wood has been left “far from a useful fireplace / To warm the frozen swamp as best it "
         "could,” which is gently absurd. But “as best it could” gives the pile the patience of a worker, and the closing phrase, “the slow "
         "smokeless burning of decay,” is accurate as well as beautiful. Rot is a slow fire, and the long vowels make the line itself take its "
         "time. The speaker went out looking for a sign and found that effort does not stay where we put it or serve whom we meant it for. The poem "
         "does not say whether that ought to comfort him. It leaves him standing in the cold beside something that is, in its way, still giving off "
         "heat."]),
    "tips": ["A poem moves. Ask what the speaker knows at the end that was missing at the beginning.",
             "Quote short phrases and explain particular words in them. A long quotation with no comment earns nothing.",
             COUNT_UP],
}

VOYAGE = {
    "id": "prose-voyage", "kind": "Prose Fiction Analysis", "title": "Katherine Mansfield, “The Voyage”", "minutes": 40,
    "skill": "lit_prose_narration",
    "stimulus": _passage(
        "Katherine Mansfield, “The Voyage”", TEXTS["voyage"],
        "The opening of the story, first published in 1921 and collected in The Garden Party and Other Stories, 1922. The Picton boat is a night "
        "ferry in New Zealand. An “ulster” is a long, heavy overcoat."),
    "parts": _essay(
        "The passage below is the opening of Katherine Mansfield’s short story “The Voyage” (1921). Fenella, a young girl, is brought to the harbor "
        "at night to leave on a boat with her grandmother.\n\nRead the passage carefully. Write an essay that analyzes how Mansfield uses literary "
        "elements and techniques to convey Fenella’s complex experience of the departure.\n\nIn your essay, state a thesis that offers an "
        "interpretation of the passage, support it with specific evidence from the text, explain how that evidence supports your reasoning, and "
        "write in clear, correct English.",
        "The essay offers an interpretation of what the departure is like for Fenella, for instance how much she understands and how it reaches "
        "her. Do not accept a plot summary, or a sentence saying only that she feels many emotions.",
        ["The essay refers to the passage, even if mostly by retelling the farewell.",
         "Some references are specific (quoted words, a described gesture or image), and the essay explains how at least one of them supports the "
         "interpretation, even if the links between ideas are weak.",
         "Every main claim has specific evidence, the claims form a line of reasoning, and the essay explains how at least one element, such as "
         "narration limited to what Fenella sees and hears, contributes to the meaning.",
         "The essay explains consistently, and it shows how several elements work, for instance the point of view, the comparisons a child would "
         "make, the small objects, the clipped dialogue, and the wharf that seems to move away."],
        "The essay keeps hold of something complicated. Examples: Fenella is excited and afraid at the same time; not being told is both a "
        "protection and a hurt; the reader knows more than she does and still not everything. The idea has to run through the essay.",
        ["Nobody in the opening of “The Voyage” tells Fenella why she is leaving or for how long. Mansfield does not tell the reader either. She "
         "keeps the narration so near to the child that adult sorrow arrives only as Fenella meets it, in gestures, objects and scraps of speech. A "
         "child’s eye makes the night strange and even delightful, and for a while that shelters her. But the same closeness means that when "
         "understanding comes, it comes all at once, and she has to bear it alone.",
         "The wharf is described as Fenella would see it, by comparison with things a child knows. A lantern hangs on a wood-pile “like the stalk "
         "of a huge black mushroom”; a boy in a white shawl looks “like a baby fly that had fallen into the cream.” These likenesses are funny, yet "
         "fear gets into them. The lantern seems “afraid to unfurl its timid, quivering light in all that blackness,” and it burns “softly, as if "
         "for itself.” A lamp cannot be timid. The feeling belongs to a small person who is herself surrounded by the dark, and who has not said "
         "that she is scared because nobody has asked. The narration says it for her by giving it to the lantern.",
         "The adults, meanwhile, are in a hurry and will not say why. Fenella’s father walks “with quick, nervous strides” and speaks “briefly,” "
         "and his talk with his mother is all luggage and tickets: “That’s right.” Fenella can tell there is something behind it. She sees that “he "
         "looked tired and sad” although “he sounded stern,” and her eager watching suggests that she is used to finding things out this way. Even "
         "the umbrella she has been given to carry joins the grown-ups, its swan’s head pecking her shoulder “as if it too wanted her to hurry.” "
         "Everything that evening is pushing her along.",
         "The farewell breaks through this reserve, and Mansfield records it as a series of surprises. Noise covers the words, so that Fenella “saw "
         "her father’s lips say” a message and has to read it. “To her surprise” he takes off his hat. The grandmother, who has bustled through the "
         "scene, sobs, “God bless you, my own brave son!” What he has needed to be brave about is never stated. Fenella’s response is to turn her "
         "back, swallow, and frown “terribly at a little green star on a mast head.” This is a child refusing to cry. She has caught the family "
         "habit. Like her father, she covers grief with sternness and hopes that no one will look closely.",
         "The habit fails her when her own turn comes. She holds on to his coat and asks the only question that matters, “How long am I going to "
         "stay?” He will not look at her. He shakes her off “gently, and gently said” that they will see, and the repeated word makes the evasion "
         "both kinder and worse. Then he gives her a shilling. He offers it as a practical comfort, but Fenella reads it as evidence: “A shilling! "
         "She must be going away for ever!” She may be wrong about the fact. She is right about what the gift means, which is that he has no answer "
         "and knows it. The narration slides into her own exclamation, with nothing to mark it as a thought, so the reader has no calmer adult "
         "voice to turn to.",
         "The last sentences leave her with nothing but looking, which is how she has managed all evening, and now it does not work. It is the "
         "wharf that seems to go, beginning “to slip, to slide, to edge away from them,” as though the whole known world were being tactful about "
         "leaving. Her questions about the figure on shore, “or waving?—or standing alone?—or walking off by himself?”, run from the hopeful to the "
         "desolate, and no reply comes. What is left is a clock face and “little patches” of light on the hills. They are pretty, as the boat was. "
         "The beauty has not gone out of the night. It has only moved to where she cannot reach it, and she has begun to know this without anyone "
         "having told her."]),
    "tips": ["Ask who is seeing each thing. In a passage told close to one character, the descriptions are evidence about that character.",
             "Keep to what the passage gives you. If a cause is never stated, say so and explain the effect of leaving it out.",
             COUNT_UP],
}

WORKS = [
    ("The Age of Innocence", "Edith Wharton"), ("Atonement", "Ian McEwan"), ("Beloved", "Toni Morrison"), ("Ceremony", "Leslie Marmon Silko"),
    ("The Cherry Orchard", "Anton Chekhov"), ("Death of a Salesman", "Arthur Miller"), ("Fences", "August Wilson"),
    ("The Glass Menagerie", "Tennessee Williams"), ("Great Expectations", "Charles Dickens"), ("The Great Gatsby", "F. Scott Fitzgerald"),
    ("The House of Mirth", "Edith Wharton"), ("Invisible Man", "Ralph Ellison"), ("Jane Eyre", "Charlotte Brontë"),
    ("The Joy Luck Club", "Amy Tan"), ("Long Day’s Journey into Night", "Eugene O’Neill"),
    ("Love in the Time of Cholera", "Gabriel García Márquez"), ("Middlemarch", "George Eliot"), ("Never Let Me Go", "Kazuo Ishiguro"),
    ("The Odyssey", "Homer"), ("One Hundred Years of Solitude", "Gabriel García Márquez"), ("Our Town", "Thornton Wilder"),
    ("Pachinko", "Min Jin Lee"), ("Persuasion", "Jane Austen"), ("The Piano Lesson", "August Wilson"),
    ("A Raisin in the Sun", "Lorraine Hansberry"), ("The Remains of the Day", "Kazuo Ishiguro"),
    ("A Streetcar Named Desire", "Tennessee Williams"), ("Tess of the d’Urbervilles", "Thomas Hardy"),
    ("Their Eyes Were Watching God", "Zora Neale Hurston"), ("To the Lighthouse", "Virginia Woolf"), ("Villette", "Charlotte Brontë"),
    ("Waiting", "Ha Jin"), ("Waiting for Godot", "Samuel Beckett"), ("Washington Square", "Henry James"),
    ("Wide Sargasso Sea", "Jean Rhys"),
]

WAITING = {
    "id": "argument-waiting", "kind": "Literary Argument", "title": "A Character Who Waits", "minutes": 40, "skill": "lit_prose_character",
    "directions": "On the exam no passage is given for this question, and you may not look at the book. Write from memory. You do not need direct quotations if you can name particular scenes and details.",
    "parts": _essay(
        "Many novels, plays and epics put a character in the position of waiting: for a person to return, for news, for permission, for a life to "
        "begin. The waiting may be hopeful, stubborn, forced or mistaken, and it often shows more about the character than any action "
        "does.\n\nChoose a work of fiction in which a character spends an important part of the story waiting. Then write an essay that analyzes "
        "how that waiting contributes to an interpretation of the work as a whole. Do not merely summarize the plot.\n\nIn your essay, state a "
        "thesis that offers an interpretation, support it with specific evidence from the work, explain how that evidence supports your reasoning, "
        "and write in clear, correct English.\n\nYou may choose a work from the list below or another work of similar quality.\n\n"
        + "\n".join(f"{title}, {author}" for title, author in WORKS),
        "The essay makes a claim about what the waiting means in the work as a whole, one that a reader could dispute. Do not accept a statement "
        "that a character waits, or a general remark about patience that would fit any book.",
        ["The essay refers to the chosen work, even if mostly by telling its story.",
         "Some references are specific (a scene, an object, a decision), and the essay explains how at least one of them supports the "
         "interpretation, even if the links between ideas are weak.",
         "Every main claim has specific evidence from the work, and the claims form a line of reasoning about the waiting. Some of the evidence is "
         "explained and some is left as summary.",
         "The essay explains consistently how scenes from different parts of the work support its interpretation. Retelling is kept to what the "
         "reasoning needs."],
        "The essay finds a real difficulty in the work and stays with it. Examples: waiting that is both cowardice and loyalty; a reader who judges "
        "the character and also understands. Setting the character’s waiting among the customs of the work’s society can earn the point if it "
        "changes the interpretation.",
        ["Newland Archer, in Edith Wharton’s The Age of Innocence, spends the better part of his life waiting for Ellen Olenska, and when at last "
         "there is nothing to stop him from climbing a flight of stairs to see her, he sits down on a bench. The ending can look like a failure of "
         "nerve. It is better understood as the result of long training. Archer’s New York teaches its people to put off, to hint and to imagine, "
         "until the thing imagined is more valuable to them than the thing itself. By following his waiting from impatience to habit to preference, "
         "Wharton shows a society that does not need to forbid what its members want, because it has taught them to keep it at a distance.",
         "At the beginning Archer supposes that he hates to wait. He presses for his engagement to May Welland to be announced early, and he argues "
         "against the long engagement that her mother insists on. He is hurrying toward the most approved marriage in his circle, and he hurries "
         "most when Ellen, May’s unconventional cousin, has begun to interest him. In this world, Wharton writes, “the real thing was never said or "
         "done or even thought, but only represented by a set of arbitrary signs.” Archer obeys that code even as he criticizes it, since his "
         "impatience with May is the sign that stands for a feeling he cannot admit.",
         "The scene on the shore at Newport shows the habit at work. Archer, by now married, is sent to fetch Ellen from the end of a pier. He sees "
         "her from behind and makes a bargain with himself: if she does not turn before a certain sailboat passes the lighthouse, he will go back. "
         "The boat passes, she does not turn, and he walks up the hill. He has handed his decision to the wind. Later Ellen tells him that she had "
         "known he was behind her and had not looked round “on purpose.” Both of them were waiting, she knowing it and he not, and each let the "
         "silence decide. Their longing is real. So is the comfort they take in a test that is arranged to fail.",
         "Nearly thirty years later the obstacles have gone. May is dead, the rules have loosened, and Archer’s son Dallas, who has never learned "
         "to wait for anything, cheerfully arranges a visit to Ellen’s apartment in Paris. Dallas also reports what May said before she died, that "
         "Archer had given up the thing he most wanted when she asked. “She never asked me,” Archer says. His wife had seen his sacrifice, had "
         "waited for him to speak of it, and had died with it unspoken. Dallas jokes that his parents only “sat and watched each other, and guessed "
         "at what was going on underneath.” Archer was never the only person in that house who was waiting.",
         "So when he stops beneath Ellen’s balcony and sends his son up without him, he is not suddenly afraid. He pictures the room, the flowers "
         "and Ellen’s hand held out, and he hears himself say, “It’s more real to me here than if I went up.” The sentence is a defeat, because a "
         "living woman is five floors above him and he prefers the one in his mind. It is also honest. He is a man of fifty-seven who has lived on "
         "this image for half his life, and he knows that a pleasant hour of tea and conversation could destroy it. When a servant comes out and "
         "closes the shutters, Archer takes it “as if it had been the signal he waited for,” and walks back to his hotel. At Newport he let a sail "
         "decide for him; in Paris it is a shutter.",
         "The world that formed Archer was also capable of loyalty and restraint, and his son’s easy frankness, for all its charm, has no room for "
         "a feeling that lasts thirty years. But the bench is where that restraint finally leads. A society that prizes the unspoken can produce "
         "people of great delicacy, and it can bring them to the foot of the stairs, with every door open, and find that they would rather wait."]),
    "tips": ["Choose the work you know best, not the one that sounds most impressive.",
             "Pick two or three scenes from different parts of the work, and give each paragraph to what a scene shows.",
             COUNT_UP],
}

CHESNUTT = {
    "id": "prose-wife-of-his-youth", "kind": "Prose Fiction Analysis", "title": "Charles W. Chesnutt, “The Wife of His Youth”", "minutes": 40,
    "skill": "lit_prose_character",
    "stimulus": _passage(
        "Charles W. Chesnutt, “The Wife of His Youth”", TEXTS["chesnutt"],
        "The end of the story, first published in 1898 and collected in The Wife of His Youth and Other Stories of the Color Line, 1899. The lines "
        "of verse are from Shakespeare’s Hamlet."),
    "parts": _essay(
        "The passage below is the ending of Charles W. Chesnutt’s short story “The Wife of His Youth” (1898). Mr. Ryder is a leading member of a "
        "social club in a Northern city whose members are Black Americans, most of them light-skinned and prosperous. He is giving a ball at which "
        "he had planned to propose marriage to Mrs. Dixon. That afternoon an elderly woman came to his door, looking for the husband from whom "
        "slavery had separated her twenty-five years before. Asked at supper to reply to a toast to women, Mr. Ryder has just told the guests her "
        "story.\n\nRead the passage carefully. Write an essay that analyzes how Chesnutt uses literary elements and techniques to portray Mr. "
        "Ryder’s complex response to the return of his past.\n\nIn your essay, state a thesis that offers an interpretation of the passage, support "
        "it with specific evidence from the text, explain how that evidence supports your reasoning, and write in clear, correct English.",
        "The essay offers an interpretation of Mr. Ryder’s response, for instance why he tells the truth in the form of a made-up case. Do not "
        "accept a plot summary, or a sentence saying only that he is torn between past and present.",
        ["The essay refers to the passage, even if mostly by retelling the speech and its result.",
         "Some references are specific (quoted words, a described gesture or repetition), and the essay explains how at least one of them supports "
         "the interpretation, even if the links between ideas are weak.",
         "Every main claim has specific evidence, the claims form a line of reasoning, and the essay explains how at least one element, such as the "
         "repeated “Suppose,” contributes to the portrait of Mr. Ryder.",
         "The essay explains consistently, and it shows how several elements work, for instance the hypothetical story, the contrasts between "
         "husband and wife, the line from Hamlet, the look at Mrs. Dixon, and the change from “he” to “I” at the end."],
        "The essay keeps hold of something complicated. Examples: the speech is both a confession and a way of testing the room; honor costs him "
        "something and he lets that show; the wife is praised at length and never speaks. The idea has to run through the essay.",
        ["Mr. Ryder could settle his question in private. No one at the ball knows that the husband in the story is himself, and he admits that "
         "such a man would be “absolutely safe from recognition or discovery.” What he does instead is to describe himself to his guests as a "
         "stranger and ask them to judge. Chesnutt builds the scene around that disguise. Speaking of himself as “he” lets Mr. Ryder confess "
         "without yet confessing, draws a verdict from the very society he might lose, and leaves him no way to retreat. He chooses honor, but "
         "needs to hear it said aloud before he can act on it.",
         "The word that carries the speech is “Suppose.” Mr. Ryder repeats it at the head of one sentence after another, and each time the case "
         "becomes harder. First the husband has merely lost track of his wife. Then we learn “that he was young, and she much older than he; that "
         "he was light, and she was black,” and that the marriage would bind them “only if they chose to make it so after the war.” In balanced "
         "clauses he sets out every excuse the husband might use: age, color, law, distance, and at last a new love. By going through them all in "
         "front of witnesses, he uses them up. The form of a supposition also protects him, since up to the last sentence he could still sit down "
         "and let it be a story.",
         "The protection is thin, though. In describing the man’s rise “by industry, by thrift, and by study,” Mr. Ryder cannot help sounding "
         "proud, and he looks round at guests who fill his heart “with gladness.” This is the life he stands to damage. He says the man has become "
         "as different from the boy who ran away from slavery “as the day is from the night.” Moments later he quotes Polonius, for whom truth to "
         "oneself must follow “as the night the day.” The echo undoes his own comparison. He has described his past and his present as opposites, "
         "and the line he turns to for advice says that one follows the other.",
         "The wife, he says, is “not one who had walked by his side and kept pace with him in his upward struggle, but one upon whom advancing "
         "years and a laborious life had set their mark.” The sentence is painful because it is fair and also a little cold. It measures her by a "
         "climb she had no chance to make. When he corrects himself from “What would he do” to “what ought he to do,” he moves from what is likely "
         "to what is right, and it is the second question that he puts to the room.",
         "The narrator then steps back and shows Mr. Ryder from the outside. We are told only that something in his voice “seemed rather in the "
         "nature of a personal appeal,” and that his eyes rested on Mrs. Dixon “with a mingled expression of renunciation and inquiry.” He is "
         "giving her up, and he is asking whether she agrees that he must. That she is “the first to speak” is a small tragedy handled very "
         "quietly, for she answers the question without a word about what it costs her. The guests “all echoed” her sentence, and his choice "
         "becomes the rule of his community.",
         "Only when the verdict is in does the grammar change. “This is the woman, and I am the man,” he says, and the long line of supposing ends "
         "in the present tense and the first person. The title he gives her, “the wife of my youth,” is gracious, and it honors a loyalty of "
         "twenty-five years. Yet Chesnutt’s last view of her is of someone “startled and trembling at the sudden plunge into this scene of "
         "brilliant gayety.” She has been talked about with great feeling and has not been asked anything. The story admires what Mr. Ryder does, "
         "and it has every reason to. It also lets us see that acknowledging her took him one evening, and that what it will be like for her to "
         "live in his world is a question the guests’ verdict does not touch."]),
    "tips": ["Look at how a speech is built as well as what it says: what is repeated, what is held back, when “he” becomes “I.”",
             "Notice who does not speak.",
             COUNT_UP],
}

# --------------------------------------------------------------------------- AP Computer Science Principles

CSP_NOTE = (
    "On the exam these questions are about your own Create performance task program, and you can look at your Personalized Project Reference (your "
    "procedure and list code) while you write. Here, answer them about the sample program shown. The prompts are worded so that you can also answer "
    "them about your own program, which is the best practice of all. The two questions on the exam share 60 minutes; the split used here "
    "is a suggestion.")

STREAK_PROCEDURE = [
    "PROCEDURE longestStreak(goal)", "{", "   best ← 0", "   current ← 0", "   FOR EACH minutes IN practiceLog", "   {",
    "      IF(minutes ≥ goal)", "      {", "         current ← current + 1", "         IF(current > best)", "         {",
    "            best ← current", "         }", "      }", "      ELSE", "      {", "         current ← 0", "      }", "   }",
    "   RETURN(best)", "}"]
STREAK_STORE = ["practiceLog ← []", 'DISPLAY("Days to enter?")', "days ← INPUT()", "REPEAT days TIMES", "{",
                '   DISPLAY("Minutes that day?")', "   APPEND(practiceLog, INPUT())", "}"]
STREAK_CALL = ['DISPLAY("Daily goal, in minutes?")', "goal ← INPUT()", 'DISPLAY("Longest streak:")', "DISPLAY(longestStreak(goal))"]
STREAK_USE = STREAK_PROCEDURE[4:19]

STREAK = _set(
    "Sample program: Practice Streaks",
    _passage("About the program",
             "Practice Streaks is for students who are learning an instrument. The user types in how many minutes they practiced on each day, in "
             "order, and then a daily goal. The program displays the longest streak: the greatest number of days in a row on which the "
             "user met the goal.\n\n"
             "Example: with the minutes 30, 45, 10, 40, 50, 35, 0 and a goal of 30, the program displays 3, for the fourth, fifth and "
             "sixth days."),
    _code("Full program", *STREAK_PROCEDURE, "", *STREAK_STORE, *STREAK_CALL),
    _code("Project reference: Procedure, part (i)", *STREAK_PROCEDURE),
    _code("Project reference: Procedure, part (ii)", STREAK_CALL[3]),
    _code("Project reference: List, part (i)", *STREAK_STORE),
    _code("Project reference: List, part (ii)", *(line[3:] for line in STREAK_USE)))

CSP_ONE = {
    "id": "written-response-1-streaks", "kind": "Written Response 1", "title": "Practice Streaks: Design and Users", "minutes": 15,
    "skill": "csp_development", "directions": CSP_NOTE, "stimulus": STREAK,
    "parts": [{
        "label": "1",
        "prompt": "Program Design, Function, and Purpose. Before making the next version of a program, a developer can find out what its users need. "
                  "Describe one specific way you could collect information from the people who would use this program. Then explain how something "
                  "you might learn that way could lead you to change one particular feature of the program.",
        "rubric": [{"points": 1, "text":
                    "The response does all of this: names a workable way of collecting information from expected users of this program (a survey, an "
                    "interview, watching someone use it); states something that could be learned that way; and connects it to a change in "
                    "a particular feature, such as an input, a display or what the procedure computes. Accept any reasonable finding. Do not accept “ask "
                    "people if they like it” with no change described, a change unrelated to the finding, or a way of testing the code that "
                    "involves no users."}],
        "answer": "I would watch three or four music students use the program at the end of a real practice week, without helping them, and then "
                  "ask each of them what was confusing or annoying.\n\n"
                  "I might see that students do not remember their minutes for the whole week and start making numbers up, because the program "
                  "asks for every day at once. That would lead me to change the input. Instead of asking “Days to enter?” and then collecting all "
                  "the minutes in one sitting, the next version would ask for one day’s minutes each time it is opened and keep "
                  "the earlier days saved in practiceLog. The streak would then be worked out from numbers the user entered while they were "
                  "still fresh, so the result would be more accurate and the program would fit the way its users practice."}],
    "tips": ["Tie every sentence to this program. An answer that would fit any program does not earn the point.",
             "Users are the people who run the program. A classmate who reads your code is a collaborator, not a user."],
}

CSP_TWO = {
    "id": "written-response-2-streaks", "kind": "Written Response 2", "title": "Practice Streaks: Algorithm, Testing, Abstraction", "minutes": 45,
    "skill": "csp_procedures", "directions": CSP_NOTE, "stimulus": STREAK,
    "parts": [
        {"label": "2(a)",
         "prompt": "Algorithm Development. Consider the first selection statement in part (i) of the Procedure section. Suppose its condition were replaced by "
                   "the opposite condition, so that it is true whenever the original is false. Choose one specific call to the procedure, with specific "
                   "values for any data the procedure uses. State the result of the call before the change and after it, and explain why the "
                   "result is different.",
         "rubric": [{"points": 1, "text":
                     "The response identifies the first selection statement, IF(minutes ≥ goal); gives a specific goal and specific list values; states "
                     "the correct result both before and after the change; and explains the difference by saying which days each version "
                     "counts. The two results must be different. Do not accept results with no explanation, or an answer about the inner "
                     "IF(current > best)."}],
         "answer": "The first selection statement is IF(minutes ≥ goal). Its opposite is IF(minutes < goal).\n\n"
                   "Take the call longestStreak(30) when practiceLog is [30, 45, 10, 40, 50, 35, 0]. Before the change, the procedure returns 3. The "
                   "first two days meet the goal, so current reaches 2; the 10 sets current back to 0; and 40, 50 and 35 take it to 3, which is stored in "
                   "best. The final 0 resets current, and best stays 3.\n\n"
                   "After the change, the procedure returns 1. Now a day is counted only when its minutes are below 30. The third day (10) makes current 1, "
                   "but the fourth day (40) makes the condition false, so the ELSE block sets current back to 0. The last day (0) makes current 1 "
                   "again. No two days below the goal are next to each other, so best never passes 1. The changed procedure measures the "
                   "longest run of missed days, where the original measures the longest run of days on which the goal was met."},
        {"label": "2(b)",
         "prompt": "Errors and Testing. A test is useful if it would fail when the code is wrong. For the procedure in part (i) of the Procedure "
                   "section, write one specific call, with specific values for any data the procedure uses, and state the result you expect. Then "
                   "describe one mistake that a programmer could have made in writing the procedure that this test would reveal, and explain what "
                   "the test would show.",
         "rubric": [{"points": 1, "text":
                     "The response gives a specific call and list; states the correct expected result; describes a particular mistake in the "
                     "procedure’s code; and explains what the faulty version would return for this same test and why. The faulty result must be "
                     "different from the expected one. Do not accept a mistake that this test would miss, or a mistake outside the procedure, such as in "
                     "the input code."}],
         "answer": "Test: practiceLog is [30, 30] and the call is longestStreak(30). The expected result is 2, because practicing for exactly the goal "
                   "counts as meeting it and the two days are in a row.\n\n"
                   "This test would reveal a programmer’s mistake of writing IF(minutes > goal) in place of IF(minutes ≥ goal). With that mistake, 30 > 30 is "
                   "false on both days, so the ELSE block runs each time, current never goes above 0, and the procedure returns 0. The tester would "
                   "see 0 where 2 was expected. A list such as [45, 50] would not reveal the mistake, since both versions return 2 for it. The "
                   "useful test is the one that uses a value exactly equal to the goal."},
        {"label": "2(c)",
         "prompt": "Data and Procedural Abstraction. Look at the procedure in part (i) of the Procedure section and its parameter. Describe "
                   "what the parameter makes it possible to do without changing the procedure’s code, using two calls with different arguments "
                   "as examples. Then explain what the programmer would have to write if the procedure had no parameter, and how the "
                   "parameter helps manage the complexity of the program.",
         "rubric": [{"points": 1, "text":
                     "The response says what the parameter goal stands for; gives two calls with different arguments and what each finds; describes what would be "
                     "needed without the parameter (a separate procedure for each goal, or editing the code for every new goal); and "
                     "explains how that would make the program more complex. Do not accept “it makes the code shorter” without saying what "
                     "would be repeated or changed."}],
         "answer": "The parameter goal stands for the number of minutes that counts as a successful day. Because it is a parameter, one procedure can answer "
                   "the question for any goal. longestStreak(30) finds the longest run of days with at least 30 minutes. longestStreak(45) finds the longest run "
                   "of days with at least 45 minutes in the same list. For the list [30, 45, 10, 40, 50, 35, 0] the first call returns 3 and the "
                   "second returns 1.\n\n"
                   "Without a parameter, the goal would have to be written into the condition, for example IF(minutes ≥ 30). The programmer would then need "
                   "another procedure, such as longestStreak45, with the same loop and the same two counters copied into it, for every goal a user "
                   "might choose. That could not work here at all, because the user types in the goal while the program is running. Copies also "
                   "have to be kept alike: a mistake found in one would have to be corrected in all of them. With the parameter, the algorithm is written and "
                   "tested once, and the rest of the program only needs to know that longestStreak takes a goal and returns a number of days."}],
    "tips": ["Name real values. “If the input is wrong, it breaks” earns nothing; “longestStreak(30) with the list [30, 30] returns 0” does.",
             "Trace the code by hand before you state a result.",
             "Answer every part of the prompt. Each response is worth one point, and it is all or nothing."],
}

FERRY_PROCEDURE = [
    "PROCEDURE countTrips(limit)", "{", "   trips ← 1", "   load ← 0", "   i ← 1", "   REPEAT UNTIL(i > LENGTH(groups))", "   {",
    "      IF(load + groups[i] > limit)", "      {", "         trips ← trips + 1", "         load ← 0", "      }",
    "      load ← load + groups[i]", "      i ← i + 1", "   }", "   RETURN(trips)", "}"]
FERRY_STORE = ["groups ← []", 'DISPLAY("Group size? (0 to stop)")', "size ← INPUT()", "REPEAT UNTIL(size = 0)", "{", "   APPEND(groups, size)",
               "   size ← INPUT()", "}"]
FERRY_CALL = ['DISPLAY("Seats on the boat?")', "seats ← INPUT()", 'DISPLAY("Trips needed:")', "DISPLAY(countTrips(seats))"]

FERRY = _set(
    "Sample program: Ferry Line",
    _passage("About the program",
             "Ferry Line is for the captain of a small tour boat. Groups wait in line, and a group must not be split between two trips. The "
             "captain types in the size of each group in order, then 0 to stop, and then the number of seats on the boat. The program displays how many "
             "trips are needed if the groups board in order and nobody jumps the line.\n\n"
             "Example: with groups of 4, 3, 5, 2 and 6 people and a boat with 8 seats, the program displays 3. The first trip carries 4 and 3, the "
             "second carries 5 and 2, and the third carries 6."),
    _code("Full program", *FERRY_PROCEDURE, "", *FERRY_STORE, *FERRY_CALL),
    _code("Project reference: Procedure, part (i)", *FERRY_PROCEDURE),
    _code("Project reference: Procedure, part (ii)", FERRY_CALL[3]),
    _code("Project reference: List, part (i)", *FERRY_STORE),
    _code("Project reference: List, part (ii)", *(line[3:] for line in FERRY_PROCEDURE[5:15])))

CSP_THREE = {
    "id": "written-response-2-ferry", "kind": "Written Response 2", "title": "Ferry Line: Algorithm, Testing, Abstraction", "minutes": 45,
    "skill": "csp_algorithms", "directions": CSP_NOTE, "stimulus": FERRY,
    "parts": [
        {"label": "2(a)",
         "prompt": "Algorithm Development. Consider the first iteration statement in part (i) of the Procedure section, and choose one variable whose value "
                   "changes in its body. For one specific call, with specific values for any data the procedure uses, state the value of that "
                   "variable before the loop begins, after the first time through the body, and after the loop ends. Then explain what the "
                   "variable keeps track of.",
         "rubric": [{"points": 1, "text":
                     "The response names a variable that changes in the body of REPEAT UNTIL(i > LENGTH(groups)), which can be trips, load or i; gives a specific "
                     "limit and list; states all three values correctly for that call; and says what the variable means in the program (for load, the "
                     "number of people on the trip now being filled). Do not accept groups or limit, which the loop does not change."}],
         "answer": "The first iteration statement is REPEAT UNTIL(i > LENGTH(groups)). I choose the variable load, and the call countTrips(8) when groups is "
                   "[4, 3, 5, 2, 6].\n\n"
                   "Before the loop begins, load is 0. After the first time through the body it is 4: the condition 0 + 4 > 8 is false, so no new trip "
                   "is started, and the first group is added. The next groups make load 7, then 5 (because 7 + 5 > 8 starts a new trip and sets "
                   "load back to 0 first), then 7. For the last group, 7 + 6 > 8 starts another trip, so after the loop ends load is 6.\n\n"
                   "The variable load keeps track of how many people are on the trip that is being filled. The procedure compares it with the limit to decide "
                   "whether the next group still fits."},
        {"label": "2(b)",
         "prompt": "Errors and Testing. Choose two statements in the procedure in part (i) of the Procedure section whose order matters. Suppose another "
                   "programmer swapped them. Describe what would happen in one specific call, and explain whether the change causes a logic error, a "
                   "run-time error or both.",
         "rubric": [{"points": 1, "text":
                     "The response identifies two particular statements and the swap; gives a specific call and list; describes correctly what "
                     "the changed procedure does with them; and names the kind of error with a reason. A run-time error stops the program while it is "
                     "running; a logic error lets it finish, or carry on, with a wrong result. Do not accept a swap that changes nothing, such as "
                     "exchanging trips ← 1 and load ← 0."}],
         "answer": "The order of the last two statements in the loop matters: load ← load + groups[i] and then i ← i + 1. Suppose they are swapped, so that i goes "
                   "up before the group is added.\n\n"
                   "Take countTrips(8) when groups is [4, 3, 5, 2, 6]. The first time through, i is 1, so the condition looks at the first group, but i then becomes 2 "
                   "and the procedure adds groups[2], which is 3. The first group is checked and never loaded, and each group after it is added one step "
                   "early. That is a logic error: the program keeps running, but load no longer matches the people on the boat.\n\n"
                   "The swap also causes a run-time error. The fifth time through, i starts at 5 and becomes 6 before groups[6] is read. The list has "
                   "only 5 elements, and using an index greater than the length of the list produces an error message and ends the program. So the "
                   "captain never sees a number of trips."},
        {"label": "2(c)",
         "prompt": "Data and Procedural Abstraction. Think of one new piece of information that could be found by going through the list in the List section, "
                   "and that the program does not find now. Explain, in detailed steps, an algorithm that would find it. Your explanation must be "
                   "detailed enough for someone else to write the code, and it must say what is returned or displayed at the end.",
         "rubric": [{"points": 1, "text":
                     "The response names a result that depends on the elements of the list groups and that the program does not already produce; describes the "
                     "starting value of any variable; explains what is done with each element, including any condition; and says when the algorithm "
                     "stops and what it returns or displays. Accept clear English, pseudocode or both. Do not accept “loop through the list and find the "
                     "largest” with no steps, or an algorithm that gives a wrong result."}],
         "answer": "The program does not check whether every group can fit on the boat at all. A new procedure could return the size of the largest "
                   "group, so that the captain can compare it with the number of seats.\n\n"
                   "1. Create a variable called largest and set it to 0.\n"
                   "2. Go through the list groups from the first element to the last, one element at a time.\n"
                   "3. For each element, compare it with largest. If the element is greater than largest, set largest to the value of that element. "
                   "Otherwise, leave largest as it is.\n"
                   "4. When every element has been compared, return largest.\n\n"
                   "For groups [4, 3, 5, 2, 6], largest changes from 0 to 4, stays 4 at the second group, becomes 5, stays 5, and becomes 6, so the procedure returns "
                   "6. The main program could then display a warning if this number is greater than seats. Starting at 0 is safe because a "
                   "group always has at least one person."}],
    "tips": ["Make a small table of the variables and fill in a row for each time through the loop.",
             "A list index must be from 1 to the length of the list. Check the first and the last time through.",
             "In 2(c), read your steps as if you had never seen the program. If you have to guess, add a step."],
}


ITEMS = {
    "aplang": [SYNTHESIS, LINCOLN, ARGUMENT, STANTON],
    "aplit": [WOODPILE, VOYAGE, WAITING, CHESNUTT],
    "apcsp": [CSP_ONE, CSP_TWO, CSP_THREE],
}
