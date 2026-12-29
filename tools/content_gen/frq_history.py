"""Free-response tasks for AP U.S. History, World History, European History and U.S. Government.

The history tasks follow the format that starts with the May 2027 exams: three required short-answer
questions (a secondary text, a primary text, a source that is not a text; 3 points each, 40 minutes
together), one document-based question with seven documents (7 points, 60 minutes) and one required
long essay on a broad prompt that opens with a statement (6 points, 40 minutes). Each course has one
full section, a second long essay and a second document-based question. Government has the four
question types of its Section II and a second Argument Essay.

``SOURCES`` holds the quoted texts. Each was cut by script from a public-domain edition and compared
with it (``docs/fact-checks/frq-history.md`` names the edition). A few sixteenth- and
seventeenth-century texts have modern spelling, and their source lines say so.
"""
from __future__ import annotations

from . import figures as F

SOURCES = {
    "arthur": ("No one can say that the country has not profited by their work. They were largely instrumental in constructing the railways which connect the Atlantic"
        " with the Pacific. The States of the Pacific Slope are full of evidences of their industry. Enterprises profitable alike to the capitalist and to the "
        "laborer of Caucasian origin would have lain dormant but for them. ... Experience has shown that the trade of the East is the key to national wealth "
        "and influence. ... It needs no argument to show that the policy which we now propose to adopt must have a direct tendency to repel Oriental nations "
        "from us and to drive their trade and commerce into more friendly lands."),
    "songbo": ("... the word liberty makes me think of the fact that this country is the land of liberty for men of all nations except the Chinese. I consider it as "
        "an insult to us Chinese to call on us to contribute toward building in this land a pedestal for a statue of Liberty. ... As for the Chinese who are "
        "here, are they allowed to enjoy liberty as men of all other nationalities enjoy it? Are they allowed to go about everywhere free from the insults, "
        "abuse, assaults, wrongs and injuries from which men of other nationalities are free?"),
    "tr1901": ("The second object of a proper immigration law ought to be to secure by a careful and not merely perfunctory educational test some intelligent capacity"
        " to appreciate American institutions and act sanely as American citizens. ... Finally, all persons should be excluded who are below a certain standard"
        " of economic fitness to enter our industrial field as competitors with American labor. There should be proper proof of personal capacity to earn an "
        "American living and enough money to insure a decent start under American conditions. This would stop the influx of cheap labor, and the resulting "
        "competition which gives rise to so much of bitterness in American industrial life ..."),
    "ross": ("... the immigrants from the backward parts of Europe tend to weaken, if not to shatter, labor organizations in the fields they enter. They arrive "
        "needy and eager to get any work at almost any pay. ... No wonder that organized labor demands restriction of immigration. While the inrush continues, "
        "the lines of labor will be weak, forming, breaking, and reforming in the face of the intrenchments of capital."),
    "antin": ("The Declaration of Independence, like the Ten Commandments, must be taken literally and applied universally. ... The over-supply of labor is another "
        "myth of the restrictionist imagination that vanishes at one glance around the country, which shows us crops spoiling for want of harvesters, and women"
        " running to the legislature for permission to extend their legal working-day in the fields; such is the scarcity of men."),
    "coolidge": ("The other is a policy of more recent origin and seeks to shield our wage earners from the disastrous competition of a great influx of foreign peoples."
        " This has been done by the restrictive immigration law. This saves the American job for the American workmen. ... But I believe this law in principle "
        "is necessary and sound, and destined to increase greatly the public welfare. We must maintain our own economic position, we must defend our own "
        "national integrity."),
    "sentiments": ("We hold these truths to be self-evident: that all men and women are created equal; that they are endowed by their Creator with certain inalienable "
        "rights; that among these are life, liberty, and the pursuit of happiness; that to secure these rights governments are instituted, deriving their just "
        "powers from the consent of the governed. ... He has never permitted her to exercise her inalienable right to the elective franchise. He has compelled "
        "her to submit to laws, in the formation of which she had no voice. ... He has made her, if married, in the eye of the law, civilly dead. He has taken "
        "from her all right in property, even to the wages she earns."),
    "stanton": ("... if we consider her as a citizen, as a member of a great nation, she must have the same rights as all other members, according to the fundamental "
        "principles of our Government. ... The strongest reason why we ask for woman a voice in the government under which she lives; in the religion she is "
        "asked to believe; equality in social life, where she is the chief factor; a place in the trades and professions, where she may earn her bread, is "
        "because of her birthright to self-sovereignty; because, as an individual, she must rely on herself ..."),
    "terrell": ("As a nation we professed long ago to have abandoned the principle that might makes right. Before the world we pose to-day as a government whose "
        "citizens have the right to life, liberty and the pursuit of happiness. And yet, in spite of these lofty professions and noble sentiments, the present "
        "policy of this government is to hold one-half of its citizens in legal subjection to the other, without being able to assign good and sufficient "
        "reasons for such a flagrant violation of the very principles upon which it was founded. ... The injustice involved in denying woman the suffrage is "
        "not confined to the disfranchised sex alone, but extends to the nation as well, in that it is deprived of the excellent service which woman might "
        "render ..."),
    "addams": ("Unsanitary housing, poisonous sewage, contaminated water, infant mortality, the spread of contagion, adulterated food, impure milk, smoke-laden air, "
        "ill-ventilated factories, dangerous occupations, ... are the enemies which the modern cities must face and overcome, would they survive. Logically "
        "their electorate should be made up of those who can bear a valiant part in this arduous contest, those who in the past have at least attempted to care"
        " for children, to clean houses, to prepare foods, ... City housekeeping has failed partly because women, the traditional housekeepers, have not been "
        "consulted as to its multiform activities."),
    "burrill": ("If suffrage were a natural right, then women should have it, and at once, but it is not like the right to have person and property protected, which "
        "every man, woman and child already possesses. It is not a natural right, but a means of government, and therefore a matter of expediency. The question"
        " is, will government by the votes of men and women together produce better results than by men alone? ... That granting the ballot to women would "
        "greatly increase the proportion of those who neglect to vote, is clearly shown by the results of giving women the school vote."),
    "wilson": ("We have made partners of the women in this war. Shall we admit them only to a partnership of suffering and sacrifice and toil and not to a partnership"
        " of privilege and right? This war could not have been fought, either by the other nations engaged or by America, if it had not been for the services "
        "of the women—services rendered in every sphere—not merely in the fields of efforts in which we have been accustomed to see them work but wherever men "
        "have worked and upon the very skirts and edges of the battle itself. ... I tell you plainly that this measure which I urge upon you is vital to the "
        "winning of the war and to the energies alike of preparation and of battle."),
    "fiske": ("It is not too much to say that the period of five years following the peace of 1783 was the most critical moment in all the history of the American "
        "people. The dangers from which we were saved in 1788 were even greater than the dangers from which we were saved in 1865. ... With quarrels about "
        "trade and quarrels about boundaries, we seemed to be treading the old-fashioned paths of anarchy, even as they had been trodden in other ages and "
        "other parts of the world."),
    "beard": ("The movement for the Constitution of the United States was originated and carried through principally by four groups of personalty interests which had"
        " been adversely affected under the Articles of Confederation: money, public securities, manufactures, and trade and shipping. The first firm steps "
        "toward the formation of the Constitution were taken by a small and active group of men immediately interested through their personal possessions in "
        "the outcome of their labors. ... The Constitution was essentially an economic document based upon the concept that the fundamental private rights of "
        "property are anterior to government and morally beyond the reach of popular majorities."),
    "lbj": ("This administration today, here and now, declares unconditional war on poverty in America. I urge this Congress and all Americans to join with me in "
        "that effort. ... Very often a lack of jobs and money is not the cause of poverty, but the symptom. The cause may lie deeper in our failure to give our"
        " fellow citizens a fair chance to develop their own capacities, in a lack of education and training, in a lack of medical care and housing, in a lack "
        "of decent communities in which to live and bring up their children. ... But whatever the cause, our joint Federal-local effort must pursue poverty, "
        "pursue it wherever it exists—in city slums and small towns, in sharecropper shacks or in migrant worker camps, on Indian Reservations, among whites as"
        " well as Negroes, among the young as well as the aged, in the boom towns and in the depressed areas."),
    "rizal": ("... since the Filipino is regarded as a fit citizen when he is asked to pay taxes or shed his blood to defend the fatherland, why must this fitness be"
        " denied him when the question arises of granting him some right? ... The French colonies have their representatives. The question has also been raised"
        " in the English parliament of giving representation to the Crown colonies, for the others already enjoy some autonomy. The press there also is free. "
        "Only Spain, which in the sixteenth century was the model nation in civilization, lags far behind."),
    "aguinaldo": ("What is and has been the course of procedure of General Brooke in Cuba? Are not the Cubans still armed, notwithstanding negotiations for the "
        "pacification and future government of that Island are still going on? Are we, perchance, less deserving of liberty and independence than those "
        "revolutionists? ... You have aroused the ambition of the Imperialists and Expansionists of North America and both have placed their sharp claws upon "
        "your entrails! ... We do not want war; on the contrary, we wish for peace; but honourable peace, which does not make you blush nor stain your forehead"
        " with shame and confusion."),
    "guangxu": ("In promoting reforms, we have adopted certain European methods, because, while China and Europe are both alike in holding that the first object of "
        "good government should be the welfare of the people, Europe has travelled further on this road than we have, so that, by the introduction of European "
        "methods, we simply make good China’s deficiencies. ... do not the foreign Powers surround our Empire, committing frequent acts of aggression? Unless "
        "we learn and adopt the sources of their strength, our plight cannot be remedied. ... Therefore do I hereby now proclaim my intentions, so that the "
        "whole Empire may know and believe that their Sovereign is to be trusted and that the people may co-operate with me in working for reform and the "
        "strengthening of our country."),
    "gandhi": ("In effect it means this: that we want English rule without the Englishman. You want the tiger’s nature, but not the tiger; that is to say, you would "
        "make India English, and when it becomes English, it will be called not Hindustan but Englistan. This is not the Swaraj that I want. ... It must be "
        "manifest to you that, but for the railways, the English could not have such a hold on India as they have. ... This civilization is irreligion, and it "
        "has taken such a hold on the people in Europe that those who are in it appear to be half mad."),
    "plaatje": ("... if you see your countrymen and countrywomen driven from home, their homes broken up, with no hopes of redress, on the mandate of a Government to "
        "which they had loyally paid taxation without representation—driven from their homes, because they do not want to become servants; ... The deputation "
        "replied that, even in native politics there was always an appeal from the action of an induna to the native chief and from the latter to the ruler; "
        "that it was straining the loyalty of the black millions of South Africa to tell them that there was no appeal to His Majesty the King against the "
        "oppressive laws of a Parliament in which they had no representatives."),
    "sun": ("I suggest that the vast resources of China be developed internationally under a socialistic scheme, for the good of the world in general and the "
        "Chinese people in particular. ... It is my hope that as a result of this, the present spheres of influence can be abolished; the international "
        "commercial war can be done away with; the internecine capitalistic competition can be got rid of ..."),
    "polo": ("With these pieces of paper, made as I have described, he causes all payments on his own account to be made; and he makes them to pass current "
        "universally over all his kingdoms and provinces and territories, and whithersoever his power and sovereignty extends. And nobody, however important he"
        " may think himself, dares to refuse them on pain of death. ... Furthermore all merchants arriving from India or other countries, and bringing with "
        "them gold or silver or gems and pearls, are prohibited from selling to any one but the Emperor. He has twelve experts chosen for this business, men of"
        " shrewdness and experience in such affairs; these appraise the articles, and the Emperor then pays a liberal price for them in those pieces of paper. "
        "... with this paper-money they can buy what they like anywhere over the Empire, whilst it is also vastly lighter to carry about on their journeys."),
    "batuta": ("It is a great city, superb indeed; and in it they make damasks of velvet as well as those of satin (Kimkha and Atlas), which are called from the name "
        "of the city Zatuniah; ... The harbour of Zaitun is one of the greatest in the world—I am wrong; it is the greatest! I have seen there about an hundred"
        " first-class junks together; as for small ones, they were past counting."),
    "gama": ("... when they saw the present they laughed at it, saying that it was not a thing to offer to a king, that the poorest merchant from Mecca, or any "
        "other part of India, gave more, and that if he wanted to make a present it should be in gold, as the king would not accept such things. ... When the "
        "captain heard this he grew sad, and said that he had brought no gold, that, moreover, he was no merchant, but an ambassador; ... there came certain "
        "Moorish merchants, and they all depreciated the present which the captain desired to be sent to the king."),
    "barbosa": ("There were other foreign Moors in Calicut, whom they call Pardesy. These are Arabs, Persians, Guzarates, Khorasanys, and Decanys: they are great "
        "merchants, and possess in this place wives and children, and ships for sailing to all parts with all kinds of goods. They have among them a Moorish "
        "governor who rules over and chastises them, without the king meddling with them. ... And before the King of Portugal discovered the country they were "
        "so numerous and powerful in the city of Calicut, that the gentiles did not venture to dispute with them. ... And after that the King of Portugal made "
        "himself master there, and these Moors saw that they could not defend it, they began to leave the country, and little by little they went away from it,"
        " so that very few of them remain."),
    "engels": ("... when society places hundreds of proletarians in such a position that they inevitably meet a too early and an unnatural death, one which is quite "
        "as much a death by violence as that by the sword or bullet; when it deprives thousands of the necessaries of life, places them under conditions in "
        "which they cannot live—forces them, through the strong arm of the law, to remain in such conditions until that death ensues which is the inevitable "
        "consequence—knows that these thousands of victims must perish, and yet permits these conditions to remain, its deed is murder just as surely as the "
        "deed of the single individual ..."),
    "smiles": ("Whatever is done for men or classes, to a certain extent takes away the stimulus and necessity of doing for themselves; and where men are subjected to"
        " over-guidance and over-government, the inevitable tendency is to render them comparatively helpless. ... no laws, however stringent, can make the "
        "idle industrious, the thriftless provident, or the drunken sober. Such reforms can only be effected by means of individual action, economy, and "
        "self-denial; by better habits, rather than by greater rights."),
    "lassalle": ("If we were all equally strong, equally wise, equally educated, and equally rich, this idea might be regarded as a sufficient and a moral one; but "
        "since we are not so, and cannot be so, this thought is not sufficient, and therefore, in its consequences, leads necessarily to a serious immorality; "
        "for its result is that the stronger, abler, richer man exploits the weaker and becomes his master. ... This is a policeman’s idea, Gentlemen—a "
        "policeman’s idea because the State can think of itself only in the guise of a policeman whose whole office consists in preventing robbery and "
        "burglary. ... the purpose of the State is, rather, through this union to put individuals in a position to attain objects, to reach a condition of "
        "existence which they could never reach as individuals ..."),
    "bismarck": ("I feel that the State may become responsible also for the things it does not do. ... I do not believe that the “laissez faire, laissez aller, theory,”"
        " and the unadulterated political theories of Manchester, such as “let each one do what he chooses, and fare as he will,” or “who is not strong enough "
        "to stand, let him be crushed,” or “he who has will receive more, and he who has not from him let us take,” can be practised in any State, least of all"
        " in a monarchical State, governed by the father of his country."),
    "black": ("The law that free competition in labour leads to starvation wages is a law of the same kind as the law that a dose of prussic acid leads to death; ..."
        " Persons who are not desirous of committing suicide must abstain from prussic acid; persons who desire to see underpayment vanish must resist free "
        "competition in labour. ... The cure of underpayment needs to be applied at the point of payment; and the establishment of a legal minimum wage is the "
        "most direct method of application."),
    "guild": ("I feel sure my first baby was still-born through hard work and lifting. The money brought in not being sufficient to keep us all, I went out to work, "
        "and looked after my husband and step-children as well. ... I feel sure it is not so much lack of knowledge as lack of means that entails so much "
        "suffering. ... The best thing that could happen would be a system of State Maternity Homes, where working women could go for a reasonable fee and be "
        "confined, and stay for convalescence (not a workhouse system). ... I am sure if we, as a Guild, could bring this about, a lot of women’s worry would "
        "be over."),
    "locke": ("The reason why men enter into society, is the preservation of their property; ... whenever the legislators endeavour to take away, and destroy the "
        "property of the people, or to reduce them to slavery under arbitrary power, they put themselves into a state of war with the people, who are thereupon"
        " absolved from any farther obedience, and are left to the common refuge, which God hath provided for all men, against force and violence."),
    "simon": ("He looked to the right and to the left, not only upon rising but upon going to bed, at his meals, in passing through his apartments, or his gardens of"
        " Versailles, where alone the courtiers were allowed to follow him; he saw and noticed everybody; not one escaped him, not even those who hoped to "
        "remain unnoticed. ... He marked well all absentees from the Court, found out the reason of their absence, and never lost an opportunity of acting "
        "towards them as the occasion might seem to justify. ... When their names were in any way mentioned, “I do not know them,” the King would reply "
        "haughtily."),
    "voltaire": ("The English are the only people upon earth who have been able to prescribe limits to the power of kings by resisting them; and who, by a series of "
        "struggles, have at last established that wise Government where the Prince is all-powerful to do good, and, at the same time, is restrained from "
        "committing evil; where the nobles are great without insolence, though there are no vassals; and where the people share in the Government without "
        "confusion. ... The House of Lords and that of the Commons divide the legislative power under the king, but the Romans had no such balance."),
    "rousseau": ("... the depositaries of the executive power are not the people’s masters, but its officers; that it can set them up and pull them down when it likes; "
        "that for them there is no question of contract, but of obedience; and that in taking charge of the functions the State imposes on them they are doing "
        "no more than fulfilling their duty as citizens, without having the remotest right to argue about the conditions."),
    "wells": ("For a time all Asia and Western Europe enjoyed an open intercourse; all the roads were temporarily open, and representatives of every nation appeared "
        "at the court of Karakorum. The barriers between Europe and Asia set up by the religious feud of Christianity and Islam were lowered. ... We hear too "
        "much in history of the campaigns and massacres of the Mongols, and not enough of their indubitable curiosity and zest for learning. Not perhaps as an "
        "originative people, but as transmitters of knowledge and method their influence upon the world’s history has been enormous."),
    "tr_mongol": ("Few conquests have ever been so hideous and on the whole so noxious to mankind. ... The ruthless cruelty of the Mongol was practised on a scale "
        "greater than ever before or since. The Moslems feared them as much as the Christians. They put to death the Caliph, and sacked Bagdad, just as they "
        "sacked the cities of Russia and Hungary. They destroyed the Turkish tribes which ventured to resist them with the merciless thoroughness which they "
        "showed in dealing with any resistance in Europe."),
    "equiano": ("A commercial intercourse with Africa opens an inexhaustible source of wealth to the manufacturing interests of Great Britain, and to all which the "
        "slave trade is an objection. ... The abolition of slavery, so diabolical, will give a most rapid extension of manufactures, which is totally and "
        "diametrically opposite to what some interested people assert. ... The manufacturers of this country must and will, in the nature and reason of things,"
        " have a full and constant employ by supplying the African markets."),
    "burckhardt": ("In the Middle Ages both sides of human consciousness—that which was turned within as that which was turned without—lay dreaming or half awake beneath "
        "a common veil. The veil was woven of faith, illusion, and childish prepossession, through which the world and history were seen clad in strange hues. "
        "Man was conscious of himself only as member of a race, people, party, family, or corporation—only through some general category. ... In Italy this "
        "veil first melted into air; an objective treatment and consideration of the state and of all the things of this world became possible. The subjective "
        "side at the same time asserted itself with corresponding emphasis; man became a spiritual individual, and recognised himself as such."),
    "pater": ("... this theory of a Renaissance within the middle age, which seeks to establish a continuity between the most characteristic work of the middle age, "
        "the sculpture of Chartres and the windows of Le Mans, and the work of the later Renaissance, the work of Jean Cousin and Germain Pilon, and thus heals"
        " that rupture between the middle age and the Renaissance which has so often been exaggerated."),
    "woll": ("I really think that women ought to have representatives, instead of being arbitrarily governed without having any direct share allowed them in the "
        "deliberations of government. ... Women might certainly study the art of healing, and be physicians as well as nurses. ... Would men but generously "
        "snap our chains, and be content with rational fellowship, instead of slavish obedience, they would find us more observant daughters, more affectionate"
        " sisters, more faithful wives, more reasonable mothers—in a word, better citizens."),
    "eikon": ("... owning the dictates of none but God to be above me, as obliging me to consent. Better for me to die enjoying this empire of my soul, which "
        "subjects me only to God, so far as by reason or religion he directs me, than live with the title of a king, if it should carry such a vassalage with "
        "it, as not to suffer me to use my reason and conscience, in which I declare as a king, to like or dislike. So far am I from thinking the majesty of "
        "the crown of England to be bound by any coronation oath in a blind and brutish formality, to consent to whatever its subjects in Parliament shall "
        "require ..."),
    "hobbes": ("... as if every man should say to every man, “I authorize and give up my right of governing myself, to this man, or to this assembly of men, on this "
        "condition, that thou give up thy right to him, and authorize all his actions in like manner.” ... This is the generation of that great Leviathan, or "
        "rather (to speak more reverently) of that mortal god, to which we owe under the immortal God, our peace and defense. For by this authority, given him "
        "by every particular man in the commonwealth, he hath the use of so much power and strength conferred on him, that by terror thereof, he is enabled to "
        "form the wills of them all, to peace at home, and mutual aid against their enemies abroad."),
    "edward": ("... all merchants of the said kingdoms and countries may come into our kingdom of England, and anywhere else into our dominion with their merchandises"
        " whatsoever safely and securely under our defense and protection ... we will that all bailiffs and officers of fairs, cities, boroughs, and market "
        "towns shall do speedy justice from day to day without delay according to the law of merchants to the aforesaid merchants when they shall complain "
        "before them ... for every sack of wool, which the said merchants or others in their name shall buy and carry out of the realm, or cause to be brought "
        "and carried out, they will pay forty pence above the old custom of half a mark, which was paid heretofore ..."),
    "rubruck": ("I brought with me from Constantinople (being by the merchants advised so to do) pleasant fruits, muscadel wine, and delicate biscuit bread to present "
        "unto the governors of Soldaia, to the end I might obtain free passage: because they look favorably upon no man which cometh with an empty hand. ... "
        "Baatu and Sartach did cause a certain cottage to be built, upon the eastern bank of the river, for a company of Russians to dwell in to the end they "
        "might transport ambassadors and merchants in ferry-boats over that part of the river. ... they had a privilege from Baatu, whereby they were bound to "
        "none other service, but only to ferry over goers and comers: and that they received great tribute of merchants in regard thereof."),
}


SAQ_TIME = ("Suggested time: 13 minutes. The exam gives 40 minutes for all three short-answer questions. "
            "Answer each part in one to three complete sentences. You do not need a thesis.")
DBQ_TIME = ("Suggested time: 60 minutes, of which 15 are for reading the documents. In your essay: answer the prompt with a thesis that "
            "sets up a line of reasoning; describe a broader historical context; support an argument with at least four documents and with "
            "at least one piece of evidence that is not in the documents; for at least two documents, explain why the author's point of view, "
            "purpose, situation or audience matters to your argument; and show a complex understanding of the topic.")
LEQ_TIME = ("Suggested time: 40 minutes. In your essay: answer the prompt with a thesis that sets up a line of reasoning; describe a broader "
            "historical context; support an argument with at least two pieces of specific evidence; use historical reasoning (comparison, "
            "causation, or continuity and change) to organize it; and show a complex understanding of the topic. You may concentrate on one or "
            "more developments. You do not have to cover the whole period.")


def _flat(words):
    """Text wrapped in the source file, as paragraphs."""
    return "\n\n".join(" ".join(p.split()) for p in words.strip().split("\n\n"))


def _part(label, prompt, answer, *rows):
    return {"label": label, "prompt": _flat(prompt), "rubric": [{"points": 1, "text": _flat(r)} for r in rows], "answer": _flat(answer)}


def _text(title, credit, key):
    return {"type": "passage", "title": title, "text": f"Source: {credit}\n\n{SOURCES[key]}"}


def _table(title, caption, headers, rows):
    return {"type": "table", "title": title, "table": {"caption": caption, "headers": list(headers), "rows": [[str(c) for c in r] for r in rows]}}


def _figure(title, fig):
    return {"type": "figure", "title": title, "figure": fig}


def _set(title, *parts):
    return {"type": "set", "title": title, "parts": list(parts)}


def _saq(id, title, skill, stimulus, parts, tips):
    return {"id": id, "kind": "Short-Answer Question", "title": title, "minutes": 13, "skill": skill, "directions": SAQ_TIME,
            "stimulus": stimulus, "parts": parts, "tips": tips}


def _dbq(id, title, skill, prompt, documents, thesis, context, three, four, outside, sourcing, complexity, essay, tips):
    rows = ["Thesis: " + thesis, "Context: " + context, "Evidence from three documents: " + three,
            "Evidence from four documents, used in an argument: " + four, "Evidence beyond the documents: " + outside,
            "Sourcing: " + sourcing, "Complexity: " + complexity]
    return {"id": id, "kind": "Document-Based Question", "title": title, "minutes": 60, "skill": skill, "directions": DBQ_TIME,
            "stimulus": _set("Documents", *documents), "parts": [_part("A", prompt, essay, *rows)], "tips": tips}


def _leq(id, title, skill, statement, prompt, thesis, context, two, support, reasoning, complexity, essay, tips):
    rows = ["Thesis: " + thesis, "Context: " + context, "Two pieces of evidence: " + two, "Evidence used in an argument: " + support,
            "Historical reasoning: " + reasoning, "Complexity: " + complexity]
    return {"id": id, "kind": "Long Essay Question", "title": title, "minutes": 40, "skill": skill, "directions": LEQ_TIME,
            "parts": [_part("A", statement + "\n\n" + prompt, essay, *rows)], "tips": tips}


# ------------------------------------------------------------------------------------ the numbers
#
# Read on the pages named in docs/fact-checks/frq-history.md.

IMMIGRANTS = {1880: 457257, 1882: 788992, 1884: 518592, 1886: 334203, 1888: 546889, 1890: 455302, 1892: 579663, 1894: 285631,
              1896: 343267, 1898: 229299, 1900: 448572, 1902: 648743, 1904: 812870, 1906: 1100735, 1908: 782870, 1910: 1041570,
              1912: 838172, 1914: 1218480, 1916: 298826, 1918: 110618, 1920: 430001, 1922: 309556, 1924: 706896, 1926: 304488,
              1928: 307255}
SUFFRAGE_STATES = {1890: 1, 1893: 2, 1896: 4, 1911: 6, 1914: 11, 1918: 15}
ENSLAVED = {"Virginia": {1820: 425153, 1830: 469757, 1840: 449087, 1850: 472528, 1860: 490865},
            "Alabama": {1820: 47449, 1830: 117549, 1840: 253532, 1850: 342844, 1860: 435080},
            "Mississippi": {1820: 32814, 1830: 65659, 1840: 195211, 1850: 309878, 1860: 436631}}
UN_MEMBERS = {1945: 51, 1950: 60, 1955: 76, 1960: 99, 1965: 117, 1970: 127, 1975: 144, 1980: 154, 1985: 159, 1990: 159, 1995: 185, 2000: 189}
REICHSTAG = {"May 1928": {"Nazi": 12, "Social Democrat": 153, "Communist": 54, "all": 491},
             "Sept 1930": {"Nazi": 107, "Social Democrat": 143, "Communist": 77, "all": 577},
             "July 1932": {"Nazi": 230, "Social Democrat": 133, "Communist": 89, "all": 608},
             "Nov 1932": {"Nazi": 196, "Social Democrat": 121, "Communist": 100, "all": 584}}
VETOES = [("Reagan", "1981–89", 78, 9), ("H.W. Bush", "1989–93", 44, 1), ("Clinton", "1993–2001", 37, 2), ("W. Bush", "2001–09", 12, 4),
          ("Obama", "2009–17", 12, 1), ("Trump", "2017–21", 10, 1), ("Biden", "2021–25", 13, 0)]


def _thousands(n):
    return round(n / 1000)


# ------------------------------------------------------------------------------------ AP U.S. History

_IMMIGRATION_CHART = F.line_graph("Immigrants admitted to the United States, every second year, 1880–1928, in thousands", "Year", "Thousands",
                                  (1880, 1928, 8), (0, 1400, 200), [("Immigrants", [(y, _thousands(n)) for y, n in IMMIGRANTS.items()])])
_SUFFRAGE_CHART = F.bar_chart("States in which women had full voting rights, selected years", "Year", "States",
                              [str(y) for y in SUFFRAGE_STATES], list(SUFFRAGE_STATES.values()), y=(0, 16, 4), show_values=True)
_ENSLAVED_CHART = F.line_graph(
    "Enslaved population of Virginia, and of Alabama and Mississippi together, 1820–1860, in thousands", "Year", "Thousands",
    (1820, 1860, 10), (0, 1000, 200),
    [("Virginia", [(y, _thousands(n)) for y, n in ENSLAVED["Virginia"].items()]),
     ("Alabama and Mississippi", [(y, _thousands(ENSLAVED["Alabama"][y] + ENSLAVED["Mississippi"][y])) for y in ENSLAVED["Alabama"]])])

APUSH = [
    _saq("saq-constitution-historians", "Two historians on the Constitution", "apush_p3_republic",
         _set("Two interpretations",
              _text("Historian 1", "John Fiske, The Critical Period of American History, 1888", "fiske"),
              _text("Historian 2", "Charles A. Beard, An Economic Interpretation of the Constitution of the United States, 1913. "
                                   "(“Personalty” means wealth other than land, such as money, bonds and trade goods.)", "beard")),
         [_part("A", "Describe one major difference between Fiske's and Beard's explanations of why the Constitution was written.",
                """Fiske says the Constitution rescued a nation that was falling into disorder, so it served the whole people. Beard says it was
                started by a small group of men with money, public securities, manufacturing and shipping interests, who wanted a government that
                would protect their property.""",
                """States a real difference and covers both historians: for Fiske, national danger or disorder under the Articles; for Beard, the
                economic interests of a particular group. Do not accept a description of only one historian, or “they disagree about the
                Constitution” with no content."""),
          _part("B", "Explain how one event or development from 1781 to 1789 could be used to support Fiske's interpretation.",
                """Shays' Rebellion supports Fiske. In 1786 and 1787 indebted farmers in western Massachusetts closed courts by force, and the
                Confederation Congress had neither the money nor the troops to help the state put the rising down. That made many Americans fear
                that the union could not keep order, which is the danger Fiske describes.""",
                """Names a specific event or development of 1781–1789 and explains how it shows disorder or national weakness. Accept Shays'
                Rebellion, Congress's lack of power to tax, state tariffs on each other's goods, disputes between states over borders or rivers, or
                the failure to make Britain leave its western forts. Do not accept an event that is only named."""),
          _part("C", "Explain how one event or development from 1781 to 1791 could be used to support Beard's interpretation.",
                """Article I of the Constitution bars the states from issuing paper money and from passing laws that impair contracts. Those limits
                protected lenders and merchants against state laws that had helped debtors in the 1780s, so they fit Beard's view that men of
                property designed the document to guard their wealth.""",
                """Names a specific event or development and explains how it shows that economic interests drove the Constitution. Accept the limits
                on state paper money and contracts, the new power to tax and regulate commerce, delegates who owned public securities, or
                Hamilton's plan to pay the debt at full value. Do not accept a general claim that the framers were rich.""")],
         ["Part A needs both historians in the answer.", "In parts B and C, finish the thought: say why your example fits that historian."]),

    _saq("saq-war-on-poverty", "President Johnson on poverty", "apush_p8_rights_reform",
         _text("Source", "President Lyndon B. Johnson, State of the Union message to Congress, January 8, 1964", "lbj"),
         [_part("A", "Describe Johnson's argument about the causes of poverty.",
                """Johnson argues that being without a job or money is often a sign of poverty and not its cause. The deeper cause, he says, is that
                the country has failed to give all citizens a fair chance through schooling, training, medical care, housing and decent
                communities.""",
                """Says that Johnson finds the cause in unequal opportunity or in society's failure to provide such things as education, health care
                or housing. Do not accept “he says poverty is bad” or a list of places where poor people lived."""),
          _part("B", "Explain how one development in the United States from 1945 to 1964 helped lead to proposals like Johnson's.",
                """The postwar economic boom helped lead to the proposal. Suburbs, rising wages and new consumer goods made the United States look rich, so
                writers such as Michael Harrington, whose book The Other America came out in 1962, could shock readers by showing millions of people left out.
                A country that rich seemed able to afford a remedy, so a president could ask Congress to attack poverty directly.""",
                """Names a specific development of 1945–1964 and explains how it led toward federal action on poverty. Accept postwar prosperity and
                the attention drawn to those left out of it, the civil rights movement's demands for jobs and equal treatment, New Deal programs as
                a model, or the movement of industry and middle-class families out of cities. Do not accept a development with no link to
                poverty."""),
          _part("C", "Explain one way that the programs Johnson called for affected American politics or society from 1964 to 1980.",
                """Congress created Medicare and Medicaid in 1965, which made the federal government a permanent payer for the health care of older and poorer
                Americans. Nearly 20 million people enrolled in Medicare in its first three years, and the national government took on a responsibility that
                later presidents kept.""",
                """Names a specific effect between 1964 and 1980 and explains it. Accept Medicare or Medicaid, Head Start, the Job Corps, a larger
                federal role in schooling, a fall in the poverty rate, or the growth of conservative opposition to federal spending and welfare. Do
                not accept Social Security, which dates from 1935, as a new program of the 1960s.""")],
         ["Part C asks for an effect, so a program that is only named is half an answer."]),

    _saq("saq-slavery-moves", "Slavery moves southwest", "apush_p5_sectional_crisis",
         _figure("Source: decennial federal censuses, 1820–1860", _ENSLAVED_CHART),
         [_part("A", "Describe one change between 1820 and 1860 that the graph shows.",
                """The enslaved population of Alabama and Mississippi together rose more than tenfold, from about 80 thousand in 1820 to about
                872 thousand in 1860, while Virginia's rose only from about 425 thousand to about 491 thousand.""",
                """Describes a change that the graph shows, such as rapid growth in Alabama and Mississippi, slow growth in Virginia, or the two states drawing level with Virginia by 1840 and passing it by 1850. Do not accept a figure for a single year with no comparison."""),
          _part("B", "Explain one development that caused the change you described in part A.",
                """The spread of cotton growing caused it. The cotton gin made short-staple cotton profitable, and once Native nations had been
                forced off land in Alabama and Mississippi, planters rushed to grow cotton there for mills in Britain and New England. They took
                enslaved people with them or bought them from dealers who sold people out of Virginia and other older states.""",
                """Names a specific development and explains how it moved slavery southwest or increased it there. Accept the cotton gin, demand from
                textile mills, Indian removal and the opening of land, the domestic slave trade, or worn-out tobacco land in the Upper South. Do not
                accept the Atlantic slave trade as the main cause: Congress banned it from 1808."""),
          _part("C", "Explain how the pattern in the graph contributed to conflict between North and South from 1840 to 1861.",
                """Because slavery was growing and profitable in the newer cotton states, their leaders insisted that it be allowed to expand into
                the western territories. That demand clashed with Northerners who wanted the territories kept for free labor, and the fight over
                Kansas in the 1850s and the rise of the Republican Party followed from it.""",
                """Links the growth or spread of slavery to a specific conflict of 1840–1861. Accept the annexation of Texas, the debate over land taken from
                Mexico, the Compromise of 1850 and its Fugitive Slave Act, the Kansas-Nebraska Act, the Dred Scott decision, the Republican Party, or the
                early secession of the cotton states. Do not accept “the North and South disagreed about slavery” with no example.""")],
         ["Quote a number or a clear trend from the graph in part A.", "Parts B and C ask for a cause and then an effect. Keep them apart."]),

    _dbq("dbq-immigration-debate", "The debate over immigration, 1882–1925", "apush_p6_industry_labor",
         "Evaluate the extent to which economic concerns shaped the debate over immigration to the United States from 1882 to 1925.",
         [_text("Document 1", "President Chester A. Arthur, message to the Senate vetoing a bill to bar Chinese laborers for twenty years, April 4, 1882", "arthur"),
          _text("Document 2", "Saum Song Bo, letter to a New York newspaper about an appeal for money to build the pedestal of the Statue of Liberty, 1885", "songbo"),
          _text("Document 3", "President Theodore Roosevelt, first annual message to Congress, December 3, 1901", "tr1901"),
          _figure("Document 4 · Source: U.S. Department of Homeland Security, Yearbook of Immigration Statistics", _IMMIGRATION_CHART),
          _text("Document 5", "Edward A. Ross, sociologist at the University of Wisconsin, The Old World in the New, 1914", "ross"),
          _text("Document 6", "Mary Antin, writer who came to Boston from the Russian Empire as a child, They Who Knock at Our Gates: A Complete Gospel of Immigration, 1914", "antin"),
          _text("Document 7", "President Calvin Coolidge, annual message to Congress, December 3, 1924. (Coolidge has just praised a first policy that helps "
                              "wage earners, the protective tariff.)", "coolidge")],
         """Makes a claim that can be defended about how far economic concerns shaped the debate, and gives a reason or a line of argument. Example:
         “Economic concerns shaped the debate to a great extent, because both sides argued about wages and labor, but ideas about race and citizenship
         decided which immigrants were kept out.” Do not accept “Economic concerns shaped the debate a lot,” which gives no reason.""",
         """Describes, in more than a phrase, a wider development that bears on the topic. Accept industrial growth and its demand for labor, the shift
         toward immigrants from southern and eastern Europe, nativism from the 1840s on, Reconstruction's laws on citizenship, or the First World War
         and the Red Scare.""",
         """Correctly describes what at least three of the seven documents say about immigration. Describing means putting the content in your own words;
         a quotation left to speak for itself does not count.""",
         """Uses at least four documents, each correctly, to support a claim of yours about how much economic concerns mattered. A document that is
         summarized with no link to a claim does not count toward the four.""",
         """Brings in at least one specific fact that is not in the documents and connects it to the argument. Accept the Chinese Exclusion Act itself,
         the literacy test of 1917, the quota laws of 1921 and 1924, the American Protective Association, the Immigration Restriction League, the
         Knights of Labor or the American Federation of Labor, the Gentlemen's Agreement, or the Dillingham Commission. It must be different from the
         evidence used for context.""",
         """For at least two documents, explains how the author's point of view, purpose, situation or audience matters to your argument. “Coolidge was
         president” does not earn it. “Coolidge was defending a law passed that same year, so he presents it as help for workers” does.""",
         """Shows complexity in one of these ways: explains how economic and noneconomic motives worked together or changed over time; weighs a view that
         does not fit your thesis and says what it changes; or uses all seven documents, or sources four of them, in support of a complex argument.""",
         """In the decades after the Civil War, American factories, railroads and mines needed more workers than the country had, and steamships made it cheap
         to bring them. Millions came, first mainly from northern and western Europe, with a much smaller number from China, and later from Italy,
         Austria-Hungary and the Russian Empire. The debate about them drew on an older nativism that went back to the Know-Nothings of the 1850s. Economic
         concerns shaped this debate to a great extent, because both those who wanted to limit immigration and those who defended it argued about wages and
         labor. Yet ideas about race and fitness for citizenship did more than wages to decide which groups were shut out.

         Restrictionists made the wage earner their strongest argument. In 1901 Theodore Roosevelt asked Congress to exclude people below “a certain standard
         of economic fitness” in order to stop “the influx of cheap labor” (Document 3). Edward Ross, a sociologist, claimed that immigrants from what he
         called the backward parts of Europe would work at almost any pay and so weakened unions (Document 5). Leaders of the American Federation of Labor
         made the same complaint and campaigned for tighter limits on immigration, so Ross was giving a professor's support to something many union members
         already believed. By 1924 the argument had become official language. Calvin Coolidge praised the new law because it “saves the American job for the
         American workmen” (Document 7). Coolidge was defending a statute that he had signed that spring, and he had an interest in presenting it as a gain
         for ordinary voters. His wording shows that economic reasons were the ones a president expected the public to accept.

         Defenders of immigration often answered in the same terms. When Chester Arthur vetoed a bill to bar Chinese laborers for twenty years, he reminded
         the Senate that Chinese workers had been “largely instrumental” in building the railways and warned that the measure would drive Asian trade to other
         countries (Document 1). Mary Antin began from principle and wanted the Declaration of Independence “applied universally,” but she also called the
         oversupply of labor a “myth” and pointed to crops that spoiled for want of harvesters (Document 6). She was an immigrant trying to win over
         American-born readers who worried about jobs, so she had good reason to answer them on wages as well as on ideals. The numbers explain why the
         question stayed urgent: arrivals rose from about 229,000 in 1898 to more than a million in 1906, 1910 and 1914 (Document 4).

         Still, wages cannot explain who was excluded. Arthur soon signed a ten-year ban on Chinese laborers, the Chinese Exclusion Act of 1882, which also
         barred Chinese immigrants from becoming citizens, while poor Europeans kept arriving. Saum Song Bo saw this plainly. Asked to give money for the
         pedestal of the Statue of Liberty, the writer answered that the country was “the land of liberty for men of all nations except the Chinese” (Document
         2). The letter came three years after the Exclusion Act, from someone whose own people were its target, and it says nothing of wages. It complains of
         insults, assaults and a broken promise of liberty. The same pattern returned later. Roosevelt wanted a test of whether newcomers could “appreciate
         American institutions,” a cultural standard placed beside his economic one, and Ross separated “backward” Europeans from others. The National Origins
         Act of 1924 set quotas by nationality and favored northern and western Europe. If its only goal had been to protect wages, it could have limited
         every country alike. The First World War and the Red Scare had made foreigners from southern and eastern Europe look dangerous as well as poor.

         Economic and cultural motives therefore worked together. Fear for wages gave restriction broad support, including the support of unions, and it was the
         argument that leaders preferred to make in public. Beliefs about race and loyalty decided where the line was drawn, against the Chinese in 1882 and
         against southern and eastern Europeans by 1924. Economic concerns shaped the terms of the debate and helped create a majority for restriction, but they
         do not by themselves account for the laws that the debate produced.""",
         ["Group the documents by argument. An essay that goes from Document 1 to Document 7 in order rarely makes one.",
          "“Extent” asks for a judgment: say what economic concerns explain and what they do not.",
          "Evidence beyond the documents must be a specific fact, not a second description of the context."]),

    _leq("leq-federal-economy", "The federal government and the economy, 1877–1980", "apush_p7_depression_war",
         "Between 1877 and 1980, Americans disagreed about how far the federal government should regulate business and protect people from economic hardship.",
         "Evaluate the extent to which the role of the federal government in the economy changed from 1877 to 1980.",
         """Makes a claim that can be defended about how far the federal role changed, with a line of reasoning. Example: “The federal role changed greatly,
         from settling a few disputes in commerce to taking responsibility for jobs and incomes, although Americans never gave up private ownership.” Do not
         accept “The role of the government changed in many ways.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept industrialization and the growth of large corporations after
         the Civil War, the belief in laissez-faire, earlier federal support for railroads and tariffs, or the effects of the two world wars.""",
         """Gives at least two specific and accurate examples of federal economic policy or of demands for it, such as the Interstate Commerce Act, the Sherman
         Antitrust Act, the Federal Reserve, the Social Security Act, the Wagner Act or Medicare.""",
         """Uses at least two specific examples to support your claim about how much the role changed. Each has to show something: say what the government did
         that it had not done before, or what stayed the same.""",
         """Organizes the argument around change and continuity, causation or comparison. For example, it compares the federal role before and after the New
         Deal, or explains why crises enlarged it.""",
         """Shows complexity, for example by explaining both change and continuity, by showing that growth came in steps and met limits, by weighing opposition
         such as court rulings or the conservative movement, or by using four or more well-chosen examples in support of a complex argument.""",
         """After the Civil War, railroads and factories tied the country into one market, and a few corporations grew too large for any one state to control.
         Most political leaders of the time believed that the economy ran best when government left it alone, although they gave business tariffs and land
         grants. Between 1877 and 1980 the federal role in the economy changed to a great extent. Washington moved from helping business grow, to policing its
         worst practices, to accepting responsibility for jobs and incomes. The change came mostly in times of crisis, and it stopped short of public
         ownership of industry.

         The first step was regulation. Farmers who paid high rates to ship their crops pressed state governments and then Congress to act. The Interstate
         Commerce Act of 1887 made railroads the first industry under federal regulation, and the Sherman Antitrust Act of 1890 outlawed combinations in
         restraint of trade. At first both were weak. In 1894 the government used the Sherman Act against striking railroad workers, and in 1895 the Supreme
         Court ruled that it did not stop a sugar company from buying up its rivals, because manufacturing was not commerce. The laws still mattered, because
         they made private business of national size a matter for national law, and Progressives later built on them. Congress passed the Pure Food and Drug
         Act in 1906 after journalists exposed unsafe food and medicines. In 1913 it created the Federal Reserve, since the panic of 1907 had shown how little
         the government could do when banks failed. Even so, a worker who lost a job in 1913 could expect nothing from Washington.

         The Great Depression brought the largest change. By 1933 about a quarter of the labor force was out of work, and private charity and local
         governments could not pay for the relief that people needed. The New Deal did several things that Washington had not tried before. It insured bank
         deposits, paid farmers to reduce their crops, and hired millions of the unemployed on public projects. The Wagner Act of 1935 protected the right of
         workers to form unions, and the Social Security Act of the same year created old-age pensions and a system of unemployment insurance. Earlier laws
         had mostly tried to keep markets fair. These promised individuals some protection against old age and unemployment. Spending on the Second World War
         then ended mass unemployment, and in the Employment Act of 1946 Congress made it federal policy to promote high employment.

         The Great Society carried the change further in the 1960s. Medicare and Medicaid, created in 1965, made the government a major payer for health care.
         Under Richard Nixon, a Republican, the government set up the Environmental Protection Agency and Congress passed a strong Clean Air Act, both in
         1970, which shows how widely the larger role had been accepted.

         There were continuities as well. Farms, factories and banks stayed in private hands, and most programs worked through private employers and doctors.
         Opposition also lasted. The Supreme Court struck down early New Deal laws in 1935 and 1936, and in the 1970s high inflation together with slow growth
         persuaded many voters that government had become part of the problem. Congress loosened its rules for railroads in 1976 and deregulated the airlines
         in 1978, and Ronald Reagan won the presidency in 1980 with a promise to cut taxes and regulation. Social Security and Medicare were still in place
         when he did.

         The federal role therefore changed greatly between 1877 and 1980, mostly during crises and most of all in the 1930s. By 1980 most Americans expected
         Washington to act when the economy failed, which few had expected in 1877. Private ownership did not change, and Americans in 1980 were still
         arguing, as they had been a century earlier, about how far the government should go.""",
         ["Choose a few policies and explain what each one changed. A list of laws is not an argument.",
          "The prompt covers a century. You may concentrate on part of it, but say which part and why."]),

    _leq("leq-native-land", "Land and relations with Native peoples, 1607–1848", "apush_p4_jacksonian",
         "From 1607 to 1848, Native peoples met settlers and governments that wanted their land, and they responded with trade, alliances, lawsuits and war.",
         "Evaluate the extent to which competition for land shaped relations between Native peoples and British colonists or the United States from 1607 to 1848.",
         """Makes a claim that can be defended about how far competition for land shaped these relations, with a line of reasoning. Example: “Trade and
         alliances mattered as much as land while European powers competed, but after 1783 land shaped relations almost completely.” Do not accept “Land
         was very important to both sides.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept European rivalry in North America, population loss from
         disease, the growth of the tobacco or cotton economy, or the results of the Seven Years' War or the American Revolution.""",
         """Gives at least two specific and accurate examples, such as wars in the Chesapeake, Metacom's War, the Proclamation of 1763, the Treaty of
         Greenville, Tecumseh's confederacy, Worcester v. Georgia or the Indian Removal Act.""",
         """Uses at least two specific examples to support your claim about the importance of land. Say how each one shows land, or something else, driving
         events.""",
         """Organizes the argument around change over time, causation or comparison. For example, it compares relations before and after the French left
         North America in 1763.""",
         """Shows complexity, for example by showing that land and trade were linked, by explaining how Native choices shaped events, by treating differences
         between regions or nations, or by using four or more well-chosen examples in support of a complex argument.""",
         """When the English settled at Jamestown in 1607, eastern North America was already divided among many Native nations with their own towns, fields and
         rivalries. European diseases had begun to cut their numbers, and France, Spain, the Netherlands and England competed for trade and influence among
         them. In this setting land was one of several things that joined or divided Native peoples and newcomers. Competition for land shaped relations to a
         great extent throughout the period, but its importance grew. As long as European empires needed Native trade and military help, land competed with
         other interests. Once the United States had no rival east of the Mississippi, land mattered more than anything else.

         Conflict over land began early wherever the English came to farm. In Virginia tobacco wore out the soil, so planters kept taking new fields, and the
         Powhatan attacks of 1622 and 1644 were attempts to stop them. In New England the growth of colonial towns, together with pressure on Native leaders
         to accept colonial courts, led to Metacom's War in 1675 and 1676. It destroyed towns on both sides, and by its end most Native resistance in southern
         New England had been broken. In both regions the English came to stay and to farm, and that left little room for sharing the land.

         Other interests could hold this competition back. The Haudenosaunee, or Iroquois, traded furs for guns and cloth and used the rivalry between Britain
         and France to protect their position. Their trade and military strength made them worth courting, and colonial officials met them as allies in the
         Covenant Chain. The end of French power in North America in 1763 weakened that kind of bargaining. Native nations around the Great Lakes rose in
         Pontiac's War, and Britain answered with the Proclamation of 1763, which forbade settlement west of the Appalachians. The British wanted to avoid the
         cost of frontier wars, and colonists who hoped to buy western land resented the line. Even this attempt to keep the peace was about who could settle
         where.

         After independence, land became the center of federal policy. The United States needed to sell western land to pay its debts and to satisfy settlers.
         A confederacy of nations in the Ohio country defeated an American army in 1791 but lost at Fallen Timbers in 1794, and the Treaty of Greenville in
         1795 opened most of present-day Ohio. Tecumseh then built a wider alliance on the principle that land belonged to all Native peoples and could not be
         sold by one nation alone. His death in 1813 and the end of the War of 1812 removed the last hope of British support.

         The Cherokee case shows how far land had come to outweigh everything else. The Cherokee adopted a written language and a constitution, some of their leaders ran plantations worked by enslaved people, and they
         defended their rights in court. In Worcester v. Georgia in 1832 the Supreme Court held that Georgia's laws had no
         force in Cherokee territory. If trade, faith or custom had been the main issue, the Cherokee ought to have been left in peace. Georgia wanted their
         land for cotton and gold. Under the Indian Removal Act of 1830, and a treaty that no elected Cherokee official had signed, the federal government
         forced most of them west in 1838. Thousands died in camps and on the journey.

         Competition for land was therefore the strongest single influence on these relations, though not a constant one. Native nations limited it for more
         than a century by making themselves necessary as traders and allies. After 1815 the United States no longer needed them in either role, and the
         Cherokee lost their land six years after they had won in the Supreme Court.""",
         ["Say what else shaped relations (trade, alliances, religion) so that “extent” has something to be measured against.",
          "Name nations and places. “The Native Americans” as one group hides most of the evidence."]),

    _dbq("dbq-woman-suffrage", "Arguments about votes for women, 1848–1920", "apush_p7_progressive_era",
         "Evaluate the extent to which arguments about woman suffrage in the United States changed from 1848 to 1920.",
         [_text("Document 1", "Declaration of Sentiments, women's rights convention at Seneca Falls, New York, July 1848", "sentiments"),
          _text("Document 2", "Elizabeth Cady Stanton, “The Solitude of Self,” address given in Washington, D.C., January 1892", "stanton"),
          _text("Document 3", "Mary Church Terrell, president of the National Association of Colored Women, “The Justice of Woman Suffrage,” "
                              "address to the National American Woman Suffrage Association, Washington, D.C., 1900", "terrell"),
          _text("Document 4", "Jane Addams, founder of Hull House in Chicago, “The Modern City and the Municipal Franchise for Women,” address to the "
                              "National American Woman Suffrage Association, Baltimore, February 1906", "addams"),
          _figure("Document 5 · Source: compiled from the dates of state laws and votes", _SUFFRAGE_CHART),
          _text("Document 6", "Ellen Mudge Burrill, state government employee, in Anti-Suffrage Essays by Massachusetts Women, 1916", "burrill"),
          _text("Document 7", "President Woodrow Wilson, address to the Senate asking it to pass the woman suffrage amendment, September 30, 1918", "wilson")],
         """Makes a claim that can be defended about how far the arguments changed, with a line of reasoning. Example: “The arguments changed to a moderate
         extent: suffragists added claims about what women's votes would do, but never dropped the claim of equal rights.” Do not accept “Arguments about
         suffrage changed over time.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept the antislavery movement and the Second Great Awakening, the
         market revolution and the idea of separate spheres, Reconstruction and the Fifteenth Amendment, urban growth and Progressive reform, or the First
         World War.""",
         """Correctly describes the argument or information in at least three of the seven documents, in your own words.""",
         """Uses at least four documents, each correctly, to support a claim of yours about change or continuity in the arguments. A summary with no claim does
         not count toward the four.""",
         """Brings in at least one specific fact that is not in the documents and connects it to the argument. Accept the split of 1869 over the Fifteenth
         Amendment, Susan B. Anthony's arrest for voting in 1872, Minor v. Happersett, the merger of 1890, Carrie Chapman Catt's state and national plan,
         Alice Paul and the White House pickets, Muller v. Oregon, or Ida B. Wells and the 1913 parade. It must be different from the evidence used for
         context.""",
         """For at least two documents, explains how the author's point of view, purpose, situation or audience matters to your argument. “Terrell was a Black
         woman” does not earn it. Saying why that position led her to stress a principle that covered everyone does.""",
         """Shows complexity in one of these ways: explains both change and continuity and how they fit together; uses the opponents or differences among
         suffragists to qualify the argument; or uses all seven documents, or sources four of them, in support of a complex argument.""",
         """Many of the women who met at Seneca Falls in 1848 had learned politics in the campaign against slavery. The law still gave a married woman's wages
         to her husband, and custom told her to keep to the home. Over the next seventy-two years the country fought a civil war, built industrial cities and
         entered a world war. Arguments about woman suffrage changed to a considerable extent in these years. Suffragists who had begun by claiming an equal
         right added the claim that women's votes would be useful to cities and to the nation. The claim of equal right never disappeared, however, and in
         1918 a president used both.

         The first argument was one of principle. The Declaration of Sentiments took the words of the Declaration of Independence and wrote women into them:
         “all men and women are created equal” (Document 1). Its authors chose a text that their readers already honored, so that anyone who rejected their
         demand would seem to reject the Revolution. It listed the vote with other injuries, such as the loss of wages and property. Stanton was still arguing
         from principle in 1892, when she told her audience that a woman had a “birthright to self-sovereignty” because each person must finally rely on
         herself (Document 2). Nothing in that claim depended on women's work as wives and mothers.

         By the turn of the century many suffragists were making a different case. Jane Addams listed bad housing, impure milk and dangerous factories and
         said that “city housekeeping has failed partly because women, the traditional housekeepers, have not been consulted” (Document 4). Addams ran a
         settlement house among the immigrant poor of Chicago, and she knew from that work how much a family's health depended on city government. The
         argument accepted the idea that women had a special concern for home and children, and turned it into a reason for voting. It suited Progressive
         reformers, who judged a policy by its results, and it may have troubled cautious voters less than Stanton's individualism did. The legal setting
         encouraged it too, since in Minor v. Happersett in 1875 the Supreme Court had ruled that citizenship did not carry a right to vote. Suffragists had
         to persuade men, state by state. They had won four states by 1896 and eleven by 1914 (Document 5).

         Opponents met them on this ground. Ellen Mudge Burrill, writing in Massachusetts in 1916, denied that voting was a natural right and called it “a
         matter of expediency” (Document 6). She then used the poor results of the school vote to predict that
         many women would neglect the ballot. Massachusetts men
         had voted down a suffrage amendment the year before, so she was writing for the side that had just won and wanted to keep the result. By 1916 the two
         sides were often debating the same practical question, whether women's votes would improve government.

         Yet the older argument lasted. In 1900 Mary Church Terrell told the national suffrage association that keeping half the citizens “in legal
         subjection” was a “flagrant violation of the very principles upon which” the government was founded (Document 3). As president of the National
         Association of Colored Women, Terrell spoke when Southern states were taking the vote from Black men, and some White suffragists were willing to
         leave Black women out to win Southern support. An argument from equal rights covered Black women, while an argument from usefulness could be made for
         White women alone. She also mentioned the service that women could give the nation, so the two arguments could sit in one speech. Woodrow Wilson
         joined them in 1918. He called the amendment “vital to the winning of the war,” which is an argument from usefulness, but he also asked whether
         partners in sacrifice could be denied “a partnership of privilege and right” (Document 7).

         The arguments therefore changed a good deal in emphasis and less in substance. City life and war gave suffragists reasons that reached people whom a
         statement of rights had not moved, and those reasons helped to build the majority that ratified the Nineteenth Amendment in 1920. The principle of
         1848 was still in use at the end, even in a president's speech about winning a war.""",
         ["For change over time, compare two dates directly. Document 1 beside Document 4 is a good pair.",
          "Use the opponent's document. It can show how the debate moved, not only that some people disagreed.",
          "Do not write that women first voted in 1920: Document 5 shows otherwise."]),
]


# ------------------------------------------------------------------------------------ AP World History: Modern

_UN_CHART = F.line_graph("Member states of the United Nations, 1945–2000", "Year", "Members", (1940, 2000, 10), (0, 200, 50),
                         [("Members", list(UN_MEMBERS.items()))])

APWORLD = [
    _saq("saq-mongol-historians", "Two writers on the Mongols", "wh_exchange",
         _set("Two interpretations",
              _text("Writer 1", "H. G. Wells, The Outline of History, 1920", "wells"),
              _text("Writer 2", "Theodore Roosevelt, foreword to Jeremiah Curtin, The Mongols: A History, 1908", "tr_mongol")),
         [_part("A", "Describe one major difference between the two writers' judgments of the Mongol conquests.",
                """Wells thinks the Mongols' most important effect was to open routes across Asia and pass on knowledge, and he says historians dwell too much
                on massacres. Roosevelt thinks the conquests did little but harm, and he points to the sack of cities in both the Islamic world and
                Christian Europe.""",
                """States a real difference and covers both writers: for Wells, contact and the passing on of knowledge; for Roosevelt, destruction and
                cruelty. Do not accept a description of only one writer."""),
          _part("B", "Explain how one development from 1200 to 1450 could be used to support Wells's interpretation.",
                """Under the Yuan dynasty Mongol rulers brought Persian and other Muslim astronomers to China, and their methods came with them. Scholars could
                make the journey because one ruling family controlled most of the land between China and Persia, so the case fits Wells's claim that the Mongols
                were transmitters of knowledge and method.""",
                """Names a specific development of 1200–1450 and explains how it shows exchange or the passing on of knowledge. Accept revived trade on the
                Silk Roads, relay stations and passes for travelers, the spread of gunpowder or printing, the movement of craftsmen and scholars, or
                travelers such as Marco Polo. Do not accept an example that is only named."""),
          _part("C", "Explain how one development from 1200 to 1450 could be used to support Roosevelt's interpretation.",
                """In 1258 the army of Hulegu took Baghdad, killed the Abbasid caliph and a great many of the people, and ended the caliphate as a power in the
                city. The loss of a center of learning and government that had lasted five centuries supports Roosevelt's view that the conquests did
                terrible harm.""",
                """Names a specific development of 1200–1450 and explains how it shows destruction or lasting harm. Accept the sack of Baghdad, the ruin of cities
                in Khwarezm or in the lands of the Rus, heavy tribute, damage to irrigation in Persia or Iraq, or the spread of plague along routes the Mongols had
                joined. Roosevelt already mentions Baghdad, Russia and Hungary, so an answer about one of them must add something he does not say, such as the end
                of the Abbasid caliphate.""")],
         ["Parts B and C need facts that the passages do not give. If you use a place that Roosevelt names, add to what he says about it."]),

    _saq("saq-equiano-commerce", "Equiano's case for a new trade with Africa", "wh_industrial",
         _text("Source", "Olaudah Equiano, who had been enslaved as a child and had bought his freedom, The Interesting Narrative of the Life of Olaudah Equiano, "
                         "London, 1789", "equiano"),
         [_part("A", "Describe the argument that Equiano makes in the passage.",
                """Equiano argues that ending the slave trade would make Britain richer. Africans who were free to trade would buy British manufactures, so
                factory owners would gain more from ordinary commerce with Africa than from the trade in people.""",
                """Says that Equiano links abolition to economic gain for Britain, for example through African markets for British goods. Do not accept only
                “he says slavery is cruel”: that is not the argument of this passage."""),
          _part("B", "Explain how Equiano's audience or purpose may have shaped the argument in the passage.",
                """Equiano published in London while Parliament was starting to debate the slave trade, and he wanted its members and their supporters to vote
                against it. Many of his readers had money in trade or industry, so he showed them that abolition served their interests as well as their
                consciences.""",
                """Names an audience (such as British readers, manufacturers or members of Parliament) or a purpose (to win support for abolition) and
                explains how it accounts for the stress on profit. Do not accept “his purpose was to inform people.”"""),
          _part("C", "Explain one reason, other than the one Equiano gives, that slavery or the slave trade was ended in part of the Atlantic world between 1789 and 1888.",
                """Enslaved people ended it themselves in Saint-Domingue. The rising that began there in 1791 defeated the planters and then the armies that
                European states sent, and in 1804 it produced Haiti, an independent state without slavery. Planters and governments elsewhere had to reckon
                with the danger of another such revolt.""",
                """Names a specific cause and explains how it helped to end slavery or the slave trade somewhere in the Atlantic world. Accept slave resistance
                and the Haitian Revolution, religious campaigns such as those of the Quakers and evangelicals, Enlightenment ideas of natural rights, wars such
                as the American Civil War or the Spanish American wars of independence, or British naval pressure. Do not accept the profit to be made from
                trade with Africa.""")],
         ["For part B, connect the audience to a feature of this passage, not to the book in general."]),

    _saq("saq-united-nations-growth", "A growing United Nations", "wh_decolonization",
         _figure("Source: United Nations membership records", _UN_CHART),
         [_part("A", "Describe one change in United Nations membership between 1945 and 2000 that the graph shows.",
                """Membership more than doubled between 1950 and 1970, from about 60 states to about 125. Growth then slowed, and the total was the same in 1990 as
                in 1985.""",
                """Describes a change that the graph shows, with a direction and a period. Accept fast growth between 1950 and 1980, no change between 1985 and
                1990, or a new rise after 1990. Do not accept one year's figure with no comparison."""),
          _part("B", "Explain one cause of the growth in membership between 1955 and 1975.",
                """Decolonization caused it. European empires, weakened by the Second World War and challenged by nationalist movements, gave up most of their
                colonies in these years, and the new states joined the United Nations. In 1960 alone more than a dozen African countries became independent and
                were admitted.""",
                """Names decolonization or a specific part of it (such as independence in Africa in 1960, or the end of British, French or Portuguese rule in
                particular colonies) and explains how it added members. Accept a reason that empires ended, if it is tied to new states. Do not accept the
                breakup of the Soviet Union, which came later."""),
          _part("C", "Explain one way that newly independent states influenced world politics between 1955 and 1991.",
                """Leaders of new states such as Jawaharlal Nehru of India and Gamal Abdel Nasser of Egypt helped to form the Non-Aligned Movement. By refusing to
                join either military bloc, they could take aid from both the United States and the Soviet Union and could press issues such as the end
                of colonial rule that neither superpower had put first.""",
                """Names a specific action or group of new states and explains its effect on world politics. Accept the Bandung Conference, the Non-Aligned
                Movement, pressure at the United Nations against apartheid or colonial rule, oil policy in OPEC (if the state named was newly independent, such as
                Algeria), or Cold War rivalry over new states such as Angola. Do not accept “they had more votes” unless you say what the votes changed.""")],
         ["Give dates or numbers from the graph in part A.", "Check the years in each part. An example from outside them earns nothing."]),

    _dbq("dbq-critics-of-empire", "Critics of imperial rule, 1889–1922", "wh_responses",
         """Evaluate the extent to which critics of imperialism in Asia and Africa between 1889 and 1922 based their arguments on ideas that came from the imperial
         powers.""",
         [_text("Document 1", "José Rizal, Filipino doctor and novelist, “The Philippines a Century Hence,” published in a Filipino newspaper in Spain, 1889–1890", "rizal"),
          _text("Document 2", "The Guangxu Emperor of China, decree on reform, September 1898", "guangxu"),
          _text("Document 3", "Emilio Aguinaldo, president of the Philippine Republic, True Version of the Philippine Revolution, September 1899, "
                              "written during the war against the United States", "aguinaldo"),
          _text("Document 4", "Mohandas K. Gandhi, Indian Home Rule (Hind Swaraj), 1909, a dialogue in which an “Editor” states Gandhi's views and answers a “Reader.” "
                              "(“Swaraj” means self-rule.)", "gandhi"),
          _table("Document 5", "Population of South Africa at the census of 1911. The Natives Land Act of 1913 set aside about 7 percent of the land for Black "
                               "South Africans and barred them from buying land outside it. “Coloured” was the official term for people of mixed descent.",
                 ["Group", "People", "Share"], [["Black", "4,019,000", "67%"], ["White", "1,276,000", "21%"], ["Coloured", "525,000", "9%"], ["Asian", "152,000", "3%"]]),
          _text("Document 6", "Sol T. Plaatje, a founder of the South African Native National Congress, Native Life in South Africa, 1916, written in Britain after a "
                              "deputation failed to have the Natives Land Act set aside", "plaatje"),
          _text("Document 7", "Sun Yat-sen, Chinese revolutionary leader, The International Development of China, book in English, 1922", "sun")],
         """Makes a claim that can be defended about how far the critics relied on ideas from the imperial powers, with a line of reasoning. Example: “Most critics relied
         on these ideas to a great extent, because holding rulers to their own principles was the safest way to be heard, but Gandhi shows that some refused them.” Do
         not accept “Critics used many different ideas.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept industrialization and the search for markets and raw materials, the
         partition of Africa, the Opium Wars and unequal treaties, the spread of Western schooling among colonial elites, or the Enlightenment and the Atlantic
         revolutions.""",
         """Correctly describes what at least three of the seven documents say about imperial rule or how to answer it, in your own words.""",
         """Uses at least four documents, each correctly, to support a claim of yours about where the critics' ideas came from.""",
         """Brings in at least one specific fact that is not in the documents and connects it to the argument. Accept the Indian National Congress, the Meiji
         reforms, the Boxer Uprising, the Maji Maji rebellion, the Mahdist state in Sudan, the 1911 Revolution in China, or Wilson's Fourteen Points. It must be
         different from the evidence used for context.""",
         """For at least two documents, explains how the author's point of view, purpose, situation or audience matters to your argument. “Plaatje was South African”
         does not earn it. “Plaatje wrote in Britain for British readers, so he quoted principles they claimed as their own” does.""",
         """Shows complexity in one of these ways: explains that the same critic could borrow some ideas and reject others; compares colonies with states that were never
         fully colonized; explains why people without Western schooling argued differently; or uses all seven documents, or sources four of them, in support of a complex
         argument.""",
         """By the late nineteenth century industrial states had the ships, guns and money to rule or pressure most of Asia and Africa. They defended their power by saying
         that they brought law, progress and civilization. They also opened schools and universities to a small number of colonial subjects, who read about liberty and
         representative government in the language of their rulers. Critics of imperialism between 1889 and 1922 based their arguments on ideas from the imperial powers to
         a great extent, because it let them charge those powers with breaking their own rules. The borrowing was often a choice of tactics, and some critics, Gandhi above
         all, rejected Western civilization itself.

         Many critics took the rights of citizens as their standard. José Rizal asked why a Filipino who was fit to pay taxes and to die for Spain was not fit to
         have rights, and he pointed out that France and Britain were ahead of Spain in giving colonies a voice (Document 1). Rizal had studied in Europe and wrote
         for a paper read by Spanish reformers as well as Filipinos, so he appealed to Spain's pride and asked for reform where he might have called for war. Sol
         Plaatje used the same method. He complained of “taxation without representation” and of a parliament in which Black South Africans “had no
         representatives” (Document 6). His grievance was large: the Natives Land Act left about 7 percent of the land to some two-thirds of the population
         (Document 5). Plaatje was writing in Britain to persuade the British public to overrule the government of South Africa, and this explains why he stressed
         the loyalty of Black subjects to the King and used a complaint that American colonists had once made against Britain.

         Emilio Aguinaldo turned the principles of the United States against it. He asked whether Filipinos were “less deserving of liberty and independence” than the Cubans,
         whom the Americans had promised to leave free (Document 3). By 1899 he was leading an army against American troops, so he hoped to convince opponents
         of the war in the United States and other governments that his cause was the same one Americans had fought for in 1776.

         In China, which still had its own government, critics borrowed for a different purpose. The Guangxu Emperor told his subjects that foreign powers
         surrounded the empire and that it must “learn and adopt the sources of their strength” (Document 2). Japan, which had rebuilt its army, schools and
         industry on Western lines after 1868, had defeated China three years earlier, so he had a nearby example of what borrowing could do. His decree asks the
         people to trust their sovereign, and nothing in this passage mentions elections or a parliament. Sun Yat-sen went further. He proposed that China's
         resources be developed internationally “under a socialistic scheme” that would end the foreign powers' spheres of influence (Document 7). Sun wrote in
         English for foreign governments and investors after the First World War, and he used socialism, an idea born in Europe, to ask Europeans to give up their
         privileges.

         Gandhi is the strongest exception. He told Indian nationalists that they wanted “English rule without the Englishman” and called modern civilization
         “irreligion” (Document 4). His target was the kind of critic described above, who accepted Western standards and asked only that they be applied fairly.
         Even so, Gandhi had trained as a lawyer in London, and he had read Western critics of industrial life such as Ruskin and Tolstoy. Resistance that owed little to European
         thought was more common among people outside the schools. In the Maji Maji rebellion of 1905 to 1907, East Africans rose against forced cotton growing under German
         rule, and many trusted in sacred water to protect them from bullets.

         Critics who wrote for newspapers, parliaments and foreign readers therefore depended heavily on ideas from the imperial powers, and they used them with skill.
         They seldom copied them whole. Some took rights and left aside the claim that Europeans were more civilized; others took technology and refused political
         change. The surviving documents may also make the borrowing look greater than it was, because the people who left books behind were mostly the people whom Western
         schools had taught.""",
         ["The prompt is about where ideas came from. Sort the documents by that, not by country.",
          "Document 5 is evidence for a grievance. Use it together with Document 6.",
          "A ruler who borrows weapons and a writer who borrows ideas of rights are borrowing different things. Say so."]),

    _leq("leq-technology-power", "Technology and state power, 1750–2001", "wh_imperialism",
         "Between 1750 and 2001, new technologies changed production, transport, communication and war, and states tried to control and use them.",
         "Evaluate the extent to which new technologies changed the power of states between 1750 and 2001.",
         """Makes a claim that can be defended about how far technology changed the power of states, with a line of reasoning. Example: “New technologies greatly increased the
         power of industrial states over other peoples and over their own citizens, but opponents learned to use the same tools.” Do not accept “Technology made
         states powerful.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept the land and sea empires of 1450–1750, the start of industrialization in
         Britain, the Scientific Revolution, or the growth of nationalism.""",
         """Gives at least two specific and accurate examples of technologies and the states that used or faced them, such as steamships in the Opium War, railways in India,
         machine guns in Africa, radio under a dictatorship, or nuclear weapons.""",
         """Uses at least two specific examples to support your claim about the power of states. Say what a state could do with the technology that it could not do
         before.""",
         """Organizes the argument around causation, comparison, or continuity and change. For example, it compares the effects of technology before and after 1900.""",
         """Shows complexity, for example by explaining limits on what technology did, by showing gains for some states and losses for others, by showing how people used
         technology against states, or by using four or more well-chosen examples in support of a complex argument.""",
         """In 1750 the strongest states in the world included agrarian empires such as Qing China and the Ottoman Empire, and European companies in Asia still depended on the
         goodwill of local rulers. Within a century, factories and steam engines had begun to change that balance. New technologies changed the power of states to a great extent
         between 1750 and 2001. They let industrial states dominate distant societies and reach further into the lives of their own people. The advantage
         did not last in one place, however, since rivals and rebels learned to use the same tools.

         In the nineteenth century technology widened the gap between industrial states and others. During the First Opium War, from 1839 to 1842, British
         steamships moved up Chinese rivers against wind and current and attacked cities that sailing ships could not easily have reached. The Qing government had
         to open ports and give up Hong Kong. In Africa quinine lowered European deaths from malaria, and machine guns allowed small forces to defeat large ones,
         as at Omdurman in Sudan in 1898. Europeans wanted colonies for markets, raw materials and national prestige, and tools like these made conquest quicker
         and cheaper than it had been when they held only ports along the coast.

         Technology also changed how states ruled once they had conquered. The British built a railway network in India after 1853 and strung telegraph lines
         beside it. News of a rebellion went by wire, and troops followed by train. Gandhi complained in 1909 that without the railways the English could not have
         had such a hold on India. The effects were mixed even for the rulers. The same trains carried Indian nationalists to meetings of the Indian National
         Congress, and newspapers printed on modern presses spread their arguments. A tool that the state had built for control helped to create a national
         movement against it.

         In the twentieth century states used technology on their own populations and on one another with terrible results. Industrial production made the First
         World War a struggle of artillery and machine guns that killed millions. Radio carried propaganda into homes, and governments such as Nazi Germany's made
         cheap sets available for that purpose. In 1945 the United States used two atomic bombs against Japan. After the Soviet Union tested its own bomb in 1949,
         a war between the two could have ruined both. They avoided fighting each other directly and took opposite sides in Korea and Vietnam, where neither used
         its nuclear weapons.

         There were real limits. In Vietnam the United States had aircraft and helicopters in numbers its enemies could not match, and it still could not save
         South Vietnam, because its opponents had support in many villages and were ready to accept heavy losses. Late in the century governments also found
         communications harder to control. Many East Germans watched West German television in the 1980s and saw how people lived on the other side, which their
         own government could not easily explain away. Independent states gained more from technology than colonies did. Japan industrialized by its own decision
         after 1868 and became an imperial power, while India's railways were planned by the British for British needs.

         New technologies therefore did much to decide which states held power and how they used it. They did most for states that already had money and factories,
         as Britain had in 1839 and Japan by 1900. The change was smaller where an opponent could use the same tools or was willing to outlast them, as the Indian
         National Congress and the North Vietnamese showed.""",
         ["Do not write a history of inventions. Each example has to end with what it did to the power of a state.",
          "Choose examples from more than one region."]),

    _leq("leq-religion-rule", "Religion and rule, 1200–1750", "wh_belief",
         "From 1200 to 1750, rulers in many parts of the world governed subjects of different faiths and used religion to explain why they should be obeyed.",
         "Evaluate the extent to which religion strengthened the power of rulers between 1200 and 1750.",
         """Makes a claim that can be defended about how far religion strengthened rulers, with a line of reasoning. Example: “Religion strengthened rulers who shared or
         tolerated their subjects' faiths, but it weakened those who tried to force one faith on a mixed population.” Do not accept “Religion was important to
         rulers.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept the spread of Islam along trade routes, the Mongol conquests and their
         breakup, the growth of gunpowder empires, or the Protestant Reformation.""",
         """Gives at least two specific and accurate examples of rulers or states and their use of religion, such as Mansa Musa, the Safavids, Akbar, Aurangzeb, the Ottoman
         millets, the Spanish crown in the Americas or the Ming revival of Confucian learning.""",
         """Uses at least two specific examples to support your claim about the power of rulers. Say how religion helped or hurt the ruler: taxes, loyalty, law, armies or
         revolt.""",
         """Organizes the argument around comparison, causation, or continuity and change. For example, it compares two empires or two reigns in one empire.""",
         """Shows complexity, for example by explaining why the same faith strengthened one ruler and weakened another, by weighing religion against armies or trade, by
         showing change over time, or by using four or more well-chosen examples in support of a complex argument.""",
         """By 1200 Islam, Christianity, Buddhism and Hinduism each reached across many kingdoms, and merchants, soldiers and scholars carried them further in the centuries that
         followed. Conquerors often came to rule people whose beliefs they did not share. Between 1200 and 1750 religion strengthened rulers to a considerable extent. It
         gave them a reason to be obeyed and linked them to wider networks of trade and learning. The benefit depended on policy, though. Rulers who tried to impose one
         faith on mixed populations often made enemies who weakened them.

         Religion helped rulers to gain standing. Mansa Musa, who ruled Mali in the early fourteenth century, made the pilgrimage to Mecca in 1324 and spent so much gold in Cairo
         that writers remembered it for years. He brought scholars home and supported mosques and learning at Timbuktu. Islam tied Mali to the merchants of North Africa on
         whom the trans-Saharan trade depended, and it gave the king a rank that other Muslim rulers recognized. He did not force all his subjects to convert, and many in
         the countryside kept older practices. In this case shared faith at the top and tolerance below worked together.

         In the gunpowder empires religion could also make a new dynasty legitimate. Ismail, who founded the Safavid state in Persia in 1501, declared Twelver Shi'ism the official
         faith. This set his people apart from the Sunni Ottomans to the west and gave a divided region a common identity. It also had costs. Sunnis were pressed to convert,
         and the hostility between the two empires led to repeated wars, beginning with an Ottoman victory at Chaldiran in 1514. The Ottomans themselves took a different path with
         non-Muslims. They let Christian and Jewish communities keep their own religious courts and leaders in return for taxes and obedience. That arrangement helped a
         Muslim dynasty to govern the Balkans for centuries.

         The Mughal Empire offers the clearest test, because two emperors chose opposite policies. Akbar, who reigned from 1556 to 1605, ruled a mostly Hindu population. He ended the
         tax on non-Muslims, married into Rajput families and gave Hindus high offices. These steps brought him soldiers and officials and made the empire more stable.
         Aurangzeb, who reigned from 1658 to 1707, brought the tax back in 1679 and favored a stricter form of Islam. Some Rajputs rebelled when he interfered in
         a royal succession, and war with the Marathas used up his treasury. Religion was not the only cause of these troubles, since Aurangzeb's long campaigns in the south would have been costly in any case. Still, his policy gave
         people with other complaints a cause in common.

         Religion was one support among several. Cannon and cavalry won the gunpowder empires, and tax collectors paid for them. In China the Ming, who took power
         in 1368 after Mongol rule, relied on officials examined in Confucian texts, a system of ethics more than a religion, and it served the same purpose of
         teaching people why they should obey. This suggests that rulers needed a shared set of beliefs, and that religion was the most common way to supply it.

         Religion therefore strengthened rulers in many places, most of all when it joined them to trade, scholars or a common identity, and when they left other
         faiths room. Aurangzeb used it to favor one group, and some of the Rajputs, who had supplied Akbar with commanders, turned against him.""",
         ["Two rulers of one empire, such as Akbar and Aurangzeb, make a strong comparison.",
          "Show the effect on power. Describing a ruler's beliefs is not enough."]),

    _dbq("dbq-rulers-and-trade", "Rulers and long-distance trade, 1250–1520", "wh_exchange",
         "Evaluate the extent to which rulers shaped long-distance trade in Afro-Eurasia between 1250 and 1520.",
         [_text("Document 1", "William of Rubruck, Franciscan friar sent by the king of France, report on a journey to the Mongols in 1253–1255. Baatu and Sartach were Mongol "
                              "princes. (English translation of about 1600, spelling modernized)", "rubruck"),
          _text("Document 2", "Marco Polo, Venetian who served Kublai Khan, on paper money in Yuan China, from his Travels, about 1298", "polo"),
          _text("Document 3", "King Edward I of England, charter to foreign merchants, 1303. (English translation of about 1600, spelling modernized)", "edward"),
          _text("Document 4", "Ibn Battuta, Moroccan traveler and judge, on the port of Zaitun (Quanzhou) in China, which he visited in the 1340s", "batuta"),
          _table("Document 5", "Ming voyages commanded by Zheng He and paid for by the emperor. No more were sent after 1433.",
                 ["Years", "Farthest region"], [["1405–07", "South India"], ["1407–09", "South India"], ["1409–11", "South India"], ["1413–15", "Persian Gulf"],
                                               ["1417–19", "Arabia, East Africa"], ["1421–22", "Arabia, East Africa"], ["1431–33", "Persian Gulf to East Africa"]]),
          _text("Document 6", "Journal of a member of Vasco da Gama's crew, on the presents that da Gama prepared for the ruler of Calicut in India, May 1498. “They” are two of the ruler's officers.", "gama"),
          _text("Document 7", "Duarte Barbosa, Portuguese official in India, description of the coasts of East Africa and Malabar, about 1516. (“Moors” here means Muslims; "
                              "“gentiles” means Hindus.)", "barbosa")],
         """Makes a claim that can be defended about how far rulers shaped trade, with a line of reasoning. Example: “Rulers shaped the safety and cost of trade to a great extent,
         but merchants, not rulers, decided what was traded and kept the networks going.” Do not accept “Rulers had a big effect on trade.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept the Mongol conquests, the growth of trade under the Song, the spread of Islam around
         the Indian Ocean, knowledge of the monsoon winds, or the older trade of the Silk Roads.""",
         """Correctly describes what at least three of the seven documents show about trade, merchants or rulers, in your own words.""",
         """Uses at least four documents, each correctly, to support a claim of yours about how much rulers shaped trade.""",
         """Brings in at least one specific fact that is not in the documents and connects it to the argument. Accept Mongol passes for travelers, the Black Death,
         caravanserais, the Swahili city-states, Mansa Musa, the Mamluks' control of the Red Sea route, the Hanseatic League, the lateen sail, or the Portuguese
         capture of Malacca in 1511. It must be different from the evidence used for context.""",
         """For at least two documents, explains how the author's point of view, purpose, situation or audience matters to your argument. “Marco Polo was Italian” does not earn it.
         “Polo had served Kublai and wanted to amaze readers at home, so he may make the emperor's control look more complete than it was” does.""",
         """Shows complexity in one of these ways: separates what rulers controlled from what they did not; explains change from the Mongol period to the arrival of the Portuguese;
         compares land and sea routes; or uses all seven documents, or sources four of them, in support of a complex argument.""",
         """Trade had crossed Asia and the Indian Ocean for more than a thousand years before 1250. Merchants had learned the monsoon winds, and communities of Muslim traders lived in ports from
         East Africa to China. In the thirteenth century the Mongols joined most of the land route under one family. Between 1250 and 1520 rulers shaped long-distance trade to
         a considerable extent, because they decided how safe, how costly and how lawful it was. Merchants, however, built the networks and kept them alive, and
         trade usually continued when a ruler lost interest in it.

         Safe passage was the most important thing rulers could offer, and they charged for it. William of Rubruck found that Mongol princes had settled a company
         of Russians beside a river to ferry envoys and merchants, and that these men “received great tribute of merchants” for the service (Document 1). He also
         learned to bring gifts to local governors. Rubruck was a friar and not a trader, and he complains that the governors favored nobody who came “with an
         empty hand.” But it was merchants who had told him what to bring, which shows that such payments were an ordinary cost of business. In western Europe
         Edward I promised foreign merchants protection and “speedy justice” according to merchant law, and he took an extra duty on every sack of wool in return
         (Document 3). The charter was meant to attract traders and raise money, so its promises tell us what merchants wanted most from a king: security, quick
         courts and predictable taxes.

         Some rulers went further and controlled the terms of exchange. Marco Polo wrote that Kublai Khan made paper money that nobody dared to refuse and that
         merchants from India had to sell gold, silver and gems to him alone (Document 2). Polo had served the Khan and enjoyed astonishing his readers, so he may
         exaggerate how complete the control was. The Ming voyages were the largest effort of all. Between 1405 and 1433 the emperors sent Zheng He seven times, as
         far as Arabia and East Africa (Document 5). The fleets showed Chinese power and brought back tribute, but they depended entirely on the court. None sailed
         after 1433, while private Chinese merchants went on trading in Southeast Asia without them.

         The ports themselves show how much rested on merchants. Ibn Battuta thought the harbor of Zaitun the greatest in the world and counted about a hundred
         large junks there (Document 4). He mentions its silk and its ships and says nothing in this passage about a ruler. At Calicut, Barbosa described Arabs,
         Persians and Gujaratis who owned ships and had “a Moorish governor” of their own “without the king meddling with them” (Document 7). The Hindu ruler left
         this foreign community to govern itself. Its influence was plain when Vasco da Gama arrived in 1498. The ruler's officers laughed at his presents and said
         that the poorest merchant from Mecca gave more, and Muslim merchants spoke against them too (Document 6). The writer belonged to da Gama's crew and had
         every reason to blame Muslim rivals for the cold reception. Even so, the officers he quotes judged a king's envoy by what merchants usually gave.

         The Portuguese then tried a new kind of control. After 1500 they used ships with cannon to seize ports and force others to buy passes, and in 1511 they took Malacca. Barbosa reports that
         once the Portuguese king “made himself master” at Calicut, the foreign Muslims left little by little (Document 7). A ruler's force could therefore break up an old
         trading community. Even then the trade did not end, and Muslim merchants went on sailing from ports that the Portuguese did not hold.

         Rulers thus had great influence over the conditions of trade and could redirect it, by protection in the Mongol period and by violence after 1500. They
         had less influence over whether it went on at all. Merchants owned the ships and the goods, and at Zaitun and Calicut they had built up a large trade long
         before the first Portuguese fleet arrived.""",
         ["Ask of each document: does it show a ruler acting, or merchants acting without one?",
          "Document 5 has no author, but you can still use it as evidence. Source a different document.",
          "This prompt covers more than 250 years, so show some change between its beginning and its end."]),
]


# ------------------------------------------------------------------------------------ AP European History

_REICHSTAG_CHART = F.bar_chart("Seats won by three parties in elections to the German Reichstag, 1928–1932", "Election", "Seats", list(REICHSTAG),
                               [(party, [REICHSTAG[e][party] for e in REICHSTAG]) for party in ("Nazi", "Social Democrat", "Communist")],
                               y=(0, 250, 50), show_values=True)

APEURO = [
    _saq("saq-renaissance-historians", "Was the Renaissance a break with the Middle Ages?", "eu_renaissance",
         _set("Two interpretations",
              _text("Writer 1", "Jacob Burckhardt, The Civilization of the Renaissance in Italy, 1860, translated by S. G. C. Middlemore", "burckhardt"),
              _text("Writer 2", "Walter Pater, The Renaissance: Studies in Art and Poetry, first published 1873. (Cousin and Pilon were French artists of the sixteenth century. "
                                "“Middle age” here means the Middle Ages.)", "pater")),
         [_part("A", "Describe one major difference between Burckhardt's and Pater's views of the Renaissance.",
                """Burckhardt sees a sharp break: medieval people knew themselves only as members of a group, and in Italy the individual first appeared. Pater favors a theory of
                continuity, in which a renaissance had already begun within the Middle Ages, so that the difference between the two periods has been exaggerated.""",
                """States a real difference and covers both writers: for Burckhardt, a break with medieval ways of thinking that began in Italy; for Pater, a connection between
                medieval and Renaissance culture. Do not accept a description of only one writer."""),
          _part("B", "Explain how one development in Europe from about 1400 to 1600 could be used to support Burckhardt's interpretation.",
                """Italian painters and writers began to present particular people for their own sake. Portraits showed recognizable faces, and Benvenuto Cellini wrote the story of his
                own life and talent. Work of this kind fits Burckhardt's claim that people in Italy now thought of themselves as individuals and not only as members of a guild
                or family.""",
                """Names a specific development and explains how it shows individualism, a secular outlook or a break with medieval thinking. Accept portraits and self-portraits, the
                fame of artists such as Michelangelo, humanist writing on human ability such as Pico della Mirandola's, or Machiavelli's analysis of politics without
                religious rules. Do not accept an example that is only named."""),
          _part("C", "Explain how one development in Europe before 1600 could be used to support Pater's interpretation.",
                """Scholars in the twelfth and thirteenth centuries recovered Aristotle through translations from Arabic and Greek, and thinkers such as Thomas Aquinas built on him at the new
                universities. Interest in ancient learning therefore did not start in fifteenth-century Italy, which supports the idea of continuity between the periods.""",
                """Names a specific development and explains how it shows continuity between medieval and Renaissance culture. Accept the recovery of Aristotle, the growth of universities,
                Gothic sculpture, Dante or other writers in the vernacular, or the religious subjects and Church patronage of Renaissance art. An example taken from Pater's own passage,
                with nothing added, does not earn the point.""")],
         ["In parts B and C, use facts that the passages do not mention."]),

    _saq("saq-wollstonecraft", "Wollstonecraft on women and citizenship", "eu_enlightenment",
         _text("Source", "Mary Wollstonecraft, A Vindication of the Rights of Woman, London, 1792", "woll"),
         [_part("A", "Describe one argument that Wollstonecraft makes in the passage about the position of women.",
                """She argues that if men treated women as rational companions and stopped demanding obedience, women would do their duties better, both in the family and as
                citizens.""",
                """Describes one argument that is in the passage: women should have political representatives, should be able to enter work such as medicine, or would be better wives,
                mothers and citizens if they were treated as rational. Do not accept “she wants equality” with nothing more."""),
          _part("B", "Explain how one idea of the Enlightenment influenced Wollstonecraft's argument.",
                """Enlightenment writers held that human beings can use reason and that custom alone does not justify power. Wollstonecraft applies this to women.
                Since they can reason too, they ought not to be “arbitrarily governed” without a share in the decisions.""",
                """Names a specific idea, such as reason, natural rights, consent of the governed or the power of education, and explains how it appears in her argument. Accept an
                answer that shows her correcting a writer such as Rousseau, who thought girls should be educated to please men. Do not accept “she was an Enlightenment thinker” alone."""),
          _part("C", "Explain one way that political changes in France from 1789 to 1815 failed to give women the kind of citizenship that Wollstonecraft wanted.",
                """The Napoleonic Code of 1804 put a married woman under her husband's authority. Wollstonecraft had asked men for “rational fellowship, instead of
                slavish obedience,” and the new civil law made a wife's obedience a legal duty.""",
                """Names a specific law, decision or event of 1789–1815 and explains how it kept women from citizenship. Accept the rights of man and citizen applied to men only, the
                Constitution of 1791 with votes for some men and no women, the closing of women's political clubs in 1793, the execution of Olympe de Gouges, or the Napoleonic Code.
                Do not accept “women could not vote” with no law or event.""")],
         ["Part C has its own place and dates. The example must come from France between 1789 and 1815."]),

    _saq("saq-reichstag-seats", "Elections in the last years of the Weimar Republic", "eu_wwii",
         _figure("Source: official results. The Reichstag had 491 seats in 1928, 577 in 1930, 608 in July 1932 and 584 in November 1932.", _REICHSTAG_CHART),
         [_part("A", "Describe one change in the results between May 1928 and July 1932 that the chart shows.",
                """The Nazi Party went from 12 seats in May 1928 to 230 in July 1932, when it became the largest of the three parties shown. In the same years the Social Democrats fell from 153
                to 133.""",
                """Describes a change that the chart shows between those two dates, such as the rise of the Nazis, the steady growth of the Communists or the losses of the Social Democrats. Do
                not accept one figure with no comparison."""),
          _part("B", "Explain one cause of the change you described in part A.",
                """The Great Depression caused much of it. After 1929 German firms closed and unemployment rose into the millions. Many voters blamed the parties
                that had governed the republic and turned to one that promised work and national recovery.""",
                """Names a specific cause and explains how it moved votes. Accept unemployment and the withdrawal of American loans, resentment of the Treaty of Versailles, fear of communism among
                property owners, Nazi propaganda and organization, or cuts in benefits under Chancellor Brüning. Do not accept the hyperinflation of 1923 as the direct cause of a
                change that came after 1928."""),
          _part("C", "Explain how the results shown in the chart contributed to the end of democratic government in Germany by 1933.",
                """After July 1932 the Nazis and Communists together held 319 of 608 seats, so no majority could be formed without a party that opposed the
                republic. Governments went on ruling through President Hindenburg's emergency decrees, and in January 1933 his advisers persuaded him to make
                Hitler, the leader of the largest party, chancellor.""",
                """Links the results to the failure of parliamentary government. Accept the lack of a workable majority, rule by presidential decree under Article 48, the appointment of Hitler as leader
                of the largest party, or the split between Social Democrats and Communists. Do not accept “Hitler was elected dictator.”""")],
         ["In part C, use a number from the chart or the source line to show why no stable majority could be formed."]),

    _dbq("dbq-state-and-workers", "The state and the working class, 1845–1915", "eu_industry",
         """Evaluate the extent to which Europeans came to accept that the state should be responsible for the welfare of workers between 1845 and 1915.""",
         [_text("Document 1", "Friedrich Engels, German socialist whose family owned cotton mills, The Condition of the Working Class in England, 1845", "engels"),
          _text("Document 2", "Samuel Smiles, Scottish author and reformer, Self-Help, a best-selling book of advice, 1859", "smiles"),
          _text("Document 3", "Ferdinand Lassalle, German socialist, “The Workingmen's Programme,” speech to workers in Berlin, 1862. “This idea” is the view that the state should only "
                              "leave individuals free to use their abilities.", "lassalle"),
          _text("Document 4", "Otto von Bismarck, chancellor of Germany, speech to the Reichstag on a bill for accident insurance, April 2, 1881. “Manchester” stands for free-market economics.", "bismarck"),
          _text("Document 5", "Clementina Black, British campaigner for women workers, Sweated Industry and the Minimum Wage, 1907", "black"),
          _table("Document 6", "First national laws on insurance for sickness, accident and old age in five countries, 1883–1911. “Accident” means insurance or "
                               "compensation for injury at work. The table does not show every law.",
                 ["Year", "Country", "Law"],
                 [["1883", "Germany", "Sickness"], ["1884", "Germany", "Accident"], ["1887", "Austria", "Accident"], ["1888", "Austria", "Sickness"],
                  ["1889", "Germany", "Old age"], ["1894", "Norway", "Accident"], ["1897", "Britain", "Accident"], ["1898", "France", "Accident"],
                  ["1908", "Britain", "Old age"], ["1910", "France", "Old age"], ["1911", "Britain", "Sickness"]]),
          _text("Document 7", "Letter from a member of the Women's Co-operative Guild, a British organization of working-class wives, written in reply to questions from the Guild and "
                              "published in Maternity: Letters from Working-Women, 1915", "guild")],
         """Makes a claim that can be defended about how far Europeans accepted this responsibility, with a line of reasoning. Example: “By 1914 most governments had accepted a limited
         responsibility for workers, but they did so for different reasons and still expected workers to help themselves.” Do not accept “The state did more for workers over time.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept industrialization and the growth of cities, liberal economics
         after Adam Smith, Britain's Poor Law of 1834, the revolutions of 1848, the extension of the vote to working men, or the growth of trade unions.""",
         """Correctly describes what at least three of the seven documents say or show about workers and the state, in your own words.""",
         """Uses at least four documents, each correctly, to support a claim of yours about how far the state's responsibility was accepted.""",
         """Brings in at least one specific fact that is not in the documents and connects it to the argument. Accept the British Ten Hours Act of 1847, public
         health laws, Germany's Anti-Socialist Laws, the German Social Democratic Party, Pope Leo XIII's encyclical Rerum Novarum, or Lloyd George's budget of
         1909. It must be different from the evidence used for context.""",
         """For at least two documents, explains how the author's point of view, purpose, situation or audience matters to your argument. “Bismarck was a conservative” does not earn it.
         “Bismarck wanted workers to look to the emperor and not to the socialists, so he presents insurance as the duty of a monarch” does.""",
         """Shows complexity in one of these ways: explains that people reached the same policy for opposite reasons; compares countries; shows limits, such as who was left out; or uses all seven
         documents, or sources four of them, in support of a complex argument.""",
         """In the first half of the nineteenth century factories drew people into cities that had little clean water and no protection for those who were hurt, sick or out of work.
         Liberal economists taught that wages and prices should be left to the market, and Britain's Poor Law of 1834 made relief as unpleasant as possible so that people would avoid it.
         Between 1845 and 1915 Europeans came to accept to a large extent that the state had some responsibility for the welfare of workers. The change was real in law, but it was
         partial. Governments adopted it for reasons of their own, and the belief that workers should rescue themselves stayed strong.

         At the start of the period the demand came from critics of the whole system. Engels wrote in 1845 that a society which knowingly let workers die early was guilty of murder “just
         as surely” as a single killer (Document 1). He had seen Manchester while working for his family's firm, and he wrote as a socialist who wanted to accuse the middle class, so
         he chose the strongest word he could find. Samuel Smiles gave the more usual view in 1859. Help from outside made people “comparatively
         helpless,” he argued, and no law could make “the idle industrious” (Document 2). His book sold in great numbers, which suggests how widely the ideal of self-help was shared. Even then practice had begun to depart from it: the Ten Hours Act of 1847 had limited the working day of women and young people in British textile mills.

         From the 1860s the idea of a more active state spread from socialists to governments. Lassalle mocked the liberal state as a policeman who only prevents
         robbery and said that its real purpose was to help people reach what they could not reach alone (Document 3). Twenty years later Bismarck, no friend of
         socialism, used similar language. He told the Reichstag that a state could be held responsible “also for the things it does not do,” and he rejected the
         free-market rule of letting the weak be crushed (Document 4). His situation explains this. His government had banned socialist meetings and newspapers in
         1878, and he hoped that insurance would tie workers to the emperor and draw them away from the Social Democrats. He therefore spoke of “the father of his
         country” looking after the weak, and in this passage he mentions no right that workers could claim. Lassalle and Bismarck wanted an active state for
         nearly opposite reasons.

         The laws that followed show how far the idea traveled. Germany had sickness, accident and old-age insurance by 1889, and Austria, Norway, Britain and
         France passed laws of their own before 1914 (Document 6). The table also shows that acceptance was uneven. Britain, the first industrial country, had no
         national pension until 1908 and no sickness insurance until 1911.

         Many workers were still left out. Clementina Black argued in 1907 that free competition led to starvation wages as surely as poison led to death, and she asked for a legal minimum
         wage (Document 5). As a campaigner for badly paid women, she compared the market to a law of nature in order to answer those who said that it must not be touched. A working-class wife wrote a few years later that she had gone out to work while pregnant and
         believed that heavy work had cost her first baby's life (Document 7). She wanted state maternity homes, but “not a workhouse system,” a reminder that many poor people feared the help
         that the state already offered. Both writers took it for granted that the state could and should act. Their complaint was that it had not done enough.

         By 1914, then, the argument had moved a long way from Smiles. Governments in the leading industrial countries had accepted that they owed workers some
         protection, and reformers now argued about how much. Acceptance had limits. The laws in Document 6 covered particular risks, the writers of Documents 5
         and 7 were still asking for more, and Bismarck, who began it all, had cared about order at least as much as justice. Few of those in power thought of
         state help as something every worker had a right to.""",
         ["Document 2 disagrees with most of the others. Use it to show what had to change.",
          "Look for people who want the same policy for different reasons. That is a good route to the complexity point.",
          "The table can support a comparison of countries as well as a trend."]),

    _leq("leq-print-ideas", "New ways of spreading ideas, 1450–1750", "eu_reformation",
         "From 1450 to 1750, printed books, pamphlets and journals, together with new meeting places for readers, carried ideas to more Europeans than before.",
         "Evaluate the extent to which new ways of spreading ideas transformed religious and intellectual life in Europe from 1450 to 1750.",
         """Makes a claim that can be defended about how far new ways of spreading ideas transformed religion or thought, with a line of reasoning. Example: “Print transformed religious life to a great
         extent because it let reformers reach the public faster than the Church could silence them, although rulers decided where reform survived.” Do not accept “The printing press
         had a huge impact.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept Italian humanism and the recovery of ancient texts, the growth of towns and universities, criticism of the
         Church before Luther, or the strengthening of royal governments.""",
         """Gives at least two specific and accurate examples, such as Luther's pamphlets, Bibles in the vernacular, the Index of Prohibited Books, the works of Copernicus or Galileo, scientific societies
         and their journals, or coffeehouses and salons.""",
         """Uses at least two specific examples to support your claim about transformation. Say what changed because ideas could spread in the new way.""",
         """Organizes the argument around causation, comparison, or continuity and change. For example, it compares the fate of reformers before and after print.""",
         """Shows complexity, for example by weighing print against the choices of rulers, by showing that the Church and states used print too, by considering how few people could read, or by using four or
         more well-chosen examples in support of a complex argument.""",
         """Before the middle of the fifteenth century European books were copied by hand, and most were in Latin. Humanists in Italy were already collecting and correcting ancient texts, and critics such as Jan
         Hus had already attacked the wealth of the Church. Gutenberg's press with movable type, in use at Mainz by the 1450s, gave such people a new tool. New ways of spreading ideas transformed religious and
         intellectual life in Europe to a great extent between 1450 and 1750, because they allowed ideas to outrun the authorities who wanted to stop them. They did not work alone. Princes decided
         which churches survived, and in 1750 a great many Europeans, women above all, still could not read.

         The Reformation is the clearest case. Hus had been burned in 1415, and his movement stayed mainly in Bohemia. When Martin Luther attacked the sale of indulgences in 1517, printers
         spread his arguments through Germany within weeks. He went on to write short pamphlets in German, illustrated with woodcuts that even people who could not read were able to follow, and
         his German New Testament appeared in 1522. A reader could now set the words of scripture against the teaching of a priest. That was a change in religious life itself, since
         Protestants taught that faith rested on the Bible and expected believers to know it. Calvinist and other groups used print in the same way across France, the Netherlands and Scotland.

         Print alone did not make the Reformation succeed. Luther lived because Frederick of Saxony protected him, and Protestant churches lasted where a prince or a town council wanted them. The Catholic
         Church learned to use the same tool. After the Council of Trent it issued a standard catechism and printed works of devotion, and the Jesuits built schools that taught from printed
         books. It also tried to control reading through the Index of Prohibited Books, first issued by the papacy in 1559. The need for such a list shows that Church leaders believed that books were
         changing minds, and the spread of banned works from Dutch presses shows that the list could not be fully enforced.

         Intellectual life changed more slowly but as deeply. Copernicus published his theory of a sun-centered universe in 1543, and astronomers in several
         countries could work from identical diagrams and tables. Kepler and Galileo later built on a text that had reached scholars across the continent. When the
         Church condemned Galileo in 1633, his work was soon printed abroad. In 1665 the secretary of the Royal Society in London began to publish the
         Philosophical Transactions, so that experiments could be reported, repeated and criticized by people who never met. Knowledge came to depend more on
         evidence shown to a public of readers and less on the authority of ancient writers.

         By the early eighteenth century new places had joined the printed page. In coffeehouses in London and salons in Paris people of different ranks discussed
         newspapers and books, and writers such as Voltaire reached readers across borders. This public was small and mostly well off. In the countryside, where
         most Europeans lived, religious life still followed the parish calendar, and people learned more by ear than by reading.

         New ways of spreading ideas therefore transformed religious life within a few decades and intellectual life over two centuries. They broke the ability of any one institution to decide what educated
         people might think. Their effects depended on rulers who protected or punished writers, and they had only begun to reach the majority by 1750.""",
         ["Explain what print made possible. “Luther used the printing press” is evidence without an argument.",
          "A limit, such as low literacy, strengthens the essay if you say how far it reduces your claim."]),

    _leq("leq-nationalism-states", "Nationalism and European states, 1815–2001", "eu_nationalism",
         "Between 1815 and 2001, nationalism helped to create some European states, to break up others and to start wars, and at times Europeans tried to limit it.",
         "Evaluate the extent to which nationalism changed the political map of Europe from 1815 to 2001.",
         """Makes a claim that can be defended about how far nationalism changed the map, with a line of reasoning. Example: “Nationalism changed the map greatly, but usually when war or the decline of a
         great power gave national movements their chance.” Do not accept “Nationalism changed Europe a lot.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept the French Revolution and Napoleon's conquests, the settlement at Vienna in 1815, Romanticism, or the weakening of
         the Ottoman Empire.""",
         """Gives at least two specific and accurate examples, such as Greek independence, the revolutions of 1848, the unification of Italy or Germany, the breakup of Austria-Hungary, or the breakup of
         Yugoslavia.""",
         """Uses at least two specific examples to support your claim about the map. Say what nationalism itself did in each case.""",
         """Organizes the argument around causation, comparison, or continuity and change. For example, it compares nationalism that joined small states with nationalism that split large ones.""",
         """Shows complexity, for example by weighing nationalism against war, diplomacy or economics, by showing that it both united and divided, by discussing efforts to limit it such as the European
         Community, or by using four or more well-chosen examples in support of a complex argument.""",
         """The diplomats who met at Vienna in 1814 and 1815 drew the map of Europe to suit dynasties and the balance of power. Italy stayed divided, the German states formed a loose confederation, and the Austrian,
         Russian and Ottoman empires ruled many peoples. The French Revolution and Napoleon's wars had already spread the idea that a nation should govern itself. Nationalism changed the political map of Europe to a
         great extent between 1815 and 2001. It joined small states together in the nineteenth century and split large ones in the twentieth. It rarely succeeded without help, however. National movements
         reached their goals mostly when war or the collapse of an empire opened the way.

         The failures of 1848 show what nationalism could not do alone. An elected parliament in Frankfurt wrote a constitution for a united Germany, and Italians
         and Hungarians rose against Austrian rule. The Frankfurt parliament had no army, and when it offered the crown to the king of Prussia he refused it.
         Austrian and Russian troops put down the Hungarians. National feeling was strong among educated people in the towns, but it did not control soldiers or
         taxes.

         Unification came when states with armies used that feeling. Count Cavour, prime minister of Piedmont, made an alliance with France and fought Austria in 1859, while Garibaldi's volunteers took the
         south in 1860. In Germany Bismarck defeated Denmark, Austria and France in three wars between 1864 and 1871. He cared more about the power of Prussia than about the German nation, yet he needed
         nationalism, because it made the southern states willing to join a Prussian empire. Nationalism supplied the purpose and the public support, and diplomacy and war supplied the means. The result was a
         new great power in the center of Europe.

         In lands of many peoples the same idea pulled states apart. Greece won independence from the Ottoman Empire by 1830 with the help of British, French and Russian warships, and other Balkan peoples followed. In
         1867 the Habsburgs gave the Hungarians a government of their own, which left Czechs and South Slavs asking why they had not received the same. Serbian nationalism led to the assassination at Sarajevo
         in 1914. The war that followed destroyed the Austro-Hungarian, Russian, German and Ottoman empires, and the peace treaties recognized states such as Poland and Czechoslovakia. National movements had prepared
         for these states, but it took a military defeat to bring them into being. The new borders left large minorities, among them Germans in Czechoslovakia, whom Hitler used as an excuse for
         expansion in 1938.

         After 1945 many western Europeans wanted to limit nationalism. France, West Germany, Italy and three smaller countries joined their coal and steel industries in the early 1950s and formed the European Economic Community in
         1957. In eastern Europe Soviet power froze the map. When that power failed, national movements returned. The Baltic states, Ukraine and others left the Soviet Union in 1991, East and West Germany
         united in 1990, and Yugoslavia broke up in wars that included the killing of civilians to create areas with a single ethnic group. Once more the timing depended on the weakness of a larger power.

         Nationalism was therefore the most important single force in redrawing the map of Europe after 1815, and it made states and unmade them. It set the goals,
         while armies, great powers and collapsing empires decided when they were reached. The states that formed the European Economic Community kept their
         borders and shared some of their powers, so nationalism had lost part of its force in the west by the time it broke up Yugoslavia.""",
         ["Separate nationalism that joined states from nationalism that divided them.",
          "The prompt asks about the map: borders and states. Keep each example tied to that."]),

    _dbq("dbq-royal-power", "The basis and limits of royal power, 1640–1789", "eu_absolutism",
         "Evaluate the extent to which ideas about the basis and limits of royal power changed in Europe between 1640 and 1789.",
         [_text("Document 1", "Eikon Basilike (“The Royal Portrait”), a defense of King Charles I of England presented as his own words and published in 1649, ten days after his execution. "
                              "A clergyman, John Gauden, later claimed to have written it. (Spelling modernized)", "eikon"),
          _text("Document 2", "Thomas Hobbes, English philosopher who lived in France from 1640, before the civil war began, until 1651, Leviathan, 1651. (Spelling modernized)", "hobbes"),
          _text("Document 3", "John Locke, English philosopher, Second Treatise of Government, published after the Revolution of 1688", "locke"),
          _text("Document 4", "Louis de Rouvroy, duke of Saint-Simon, French nobleman, memoirs of the court of Louis XIV, written about thirty years after the events and not published in his lifetime", "simon"),
          _text("Document 5", "Voltaire, French writer who had lived in England from 1726 to 1729, Letters on England, 1733", "voltaire"),
          _table("Document 6", "Kings and representative assemblies, 1614–1772. The Estates were the assemblies of France and Sweden", ["Country", "Year", "Event"],
                 [["France", "1614", "Estates; next in 1789"], ["England", "1629", "No Parliament to 1640"], ["Denmark", "1665", "King made absolute"],
                  ["England", "1689", "Bill of Rights"], ["Sweden", "1693", "King named sole ruler"], ["Sweden", "1719", "Estates regain power"], ["Sweden", "1772", "King's coup"]]),
          _text("Document 7", "Jean-Jacques Rousseau, writer born in Geneva, The Social Contract, 1762, translated by G. D. H. Cole", "rousseau")],
         """Makes a claim that can be defended about how far ideas changed, with a line of reasoning. Example: “Ideas about the basis of royal power changed greatly, from God's choice to the people's consent, but
         most kings ruled much as before.” Do not accept “Ideas about kings changed during the Enlightenment.”""",
         """Describes a wider development that bears on the topic, in more than a phrase. Accept the wars of religion and the Thirty Years' War, the theory of divine right, the English Civil War, the
         Scientific Revolution, or the growth of armies and tax systems.""",
         """Correctly describes what at least three of the seven documents say or show about royal power, in your own words.""",
         """Uses at least four documents, each correctly, to support a claim of yours about change or continuity in ideas about royal power.""",
         """Brings in at least one specific fact that is not in the documents and connects it to the argument. Accept Bossuet's defense of divine right, the
         revocation of the Edict of Nantes, Montesquieu's separation of powers, Frederick II or another enlightened ruler, the American Revolution, or what
         happened at the Estates-General of 1789 (Document 6 gives only its date). It must be different from the evidence used for context.""",
         """For at least two documents, explains how the author's point of view, purpose, situation or audience matters to your argument. “Voltaire was French” does not earn it. “Voltaire praised England in order to
         criticize France, so he makes the English system look more balanced than it was” does.""",
         """Shows complexity in one of these ways: separates ideas from practice; explains how the same idea, such as a contract, led to opposite conclusions; compares countries; or uses all seven documents, or
         sources four of them, in support of a complex argument.""",
         """In the century before 1640 religious wars had torn Europe apart, and many people concluded that only a strong monarch could keep the peace. Kings claimed that God had chosen them, and they built larger armies
         and tax systems to match the claim. Between 1640 and 1789 ideas about the basis of royal power changed to a great extent. Writers moved the source of authority from God to the consent of the people, and some of
         them decided that a king who broke his trust could be removed. Practice changed much less. Outside Britain most kings in 1780 still ruled with few legal limits.

         The older view appears in the book published for Charles I in 1649. It declares that nothing but God stands above the king and that no coronation oath can
         force him to approve whatever Parliament asks (Document 1). The book came out just after his execution and was meant to turn a defeated king into a
         martyr, so it presents the quarrel as a matter of conscience, and this passage does not mention the taxes that he had raised without consent. Bishop
         Bossuet later taught a similar doctrine at the court of Louis XIV. For both, the basis of power was divine, and a king answered for his use of it to God
         alone.

         Hobbes defended strong government on a new basis. He imagined people agreeing with one another to give up the right of governing themselves to one man or
         one assembly (Document 2). He had left England as its quarrels turned toward civil war, and he feared disorder more than tyranny, which explains why his
         contract gives the ruler almost everything. The conclusion suited kings, but the reasoning was dangerous to them, since power now came from below. Locke
         used the same starting point to reach the opposite end. People made governments to preserve their property, he wrote, and a government that tried to take
         that property or to enslave them put itself “into a state of war with the people” (Document 3). Because his book was published after Parliament had
         replaced James II with William and Mary, it could serve as a defense of what had been done. In forty years the idea of a contract had moved from a reason
         to obey to a reason to resist.

         In France practice pointed the other way. Saint-Simon described how Louis XIV noticed every courtier at Versailles and punished absence with the words “I
         do not know them” (Document 4). He needed no new law to control his nobles, because they depended on his favor. Saint-Simon was a duke who resented the
         loss of his order's importance, so he may exaggerate, but the pattern he describes fits other evidence. The Estates-General did not meet between 1614 and
         1789, Denmark made its king absolute by law in 1665, and Sweden moved back and forth between royal and parliamentary control (Document 6). Ideas of
         consent had not yet changed most governments.

         They did change what educated people could imagine. Voltaire praised the English for setting limits “to the power of kings by resisting them” (Document 5). He had been imprisoned in the Bastille before he went to England, and his
         praise was a way to criticize France for French readers, so he passes over how few Englishmen could vote. In 1762 Rousseau went further than Locke. Rulers were only the people's “officers,” who could be set up or pulled down
         at will (Document 7). On this view a king had no contract to appeal to, only a job. Some monarchs responded by changing how they justified themselves. Frederick II of Prussia called himself the first servant of
         the state, which accepted the new language of usefulness and gave up none of his power.

         Ideas about the basis of royal power therefore changed from divine choice, to a contract that protected the ruler, to a trust that the people could end. Ideas about limits changed with them. Except in Britain and for a
         time in Sweden, kings kept their old powers until late in the eighteenth century. That gap between what readers believed and how they were governed helps to explain why the calling of the Estates-General in 1789 led so
         quickly to a demand for a new kind of government.""",
         ["Hobbes and Locke both use a contract. Explaining why they disagree is worth more than describing each one.",
          "Document 6 shows practice, not ideas. Set it against the writers.",
          "Say who a text was written for: several of these authors are attacking or defending a particular government."]),
]


# ------------------------------------------------------------------------------------ AP U.S. Government and Politics

SHORT_TIME = "Suggested time: 20 minutes. Answer every part in complete sentences. You do not need a thesis."
ESSAY_TIME = ("Suggested time: 40 minutes. In your essay: state a claim that can be defended and sets up a line of reasoning; support it with at least two pieces of specific "
              "and relevant evidence, one of them from a document in the list and the other from a different foundational document or from your knowledge of the course; explain how or "
              "why the evidence supports the claim; and respond to an opposing or alternate view by rebutting or refuting it.")
_EVIDENCE_ONE = "Evidence, first point: Gives one piece of evidence that is accurate and relevant to the topic of the prompt."


def _essay(id, title, skill, prompt, claim, two, three, reasoning, response, essay, tips):
    rows = ["Claim: " + claim, _EVIDENCE_ONE, "Evidence, second point: " + two, "Evidence, third point: " + three, "Reasoning: " + reasoning,
            "Response to another view: " + response]
    return {"id": id, "kind": "Argument Essay", "title": title, "minutes": 40, "skill": skill, "directions": ESSAY_TIME,
            "parts": [_part("A", prompt, essay, *rows)], "tips": tips}


APGOV = [
    {"id": "concept-bus-rule", "kind": "Concept Application", "title": "A federal rule for bus companies", "minutes": 20, "skill": "gov_congress", "directions": SHORT_TIME,
     "stimulus": {"type": "passage", "title": "Scenario (invented)", "text": _flat("""
         After several highway crashes, the Department of Transportation, a federal executive agency, issues a rule. Every long-distance bus must carry an electronic monitor that warns a drowsy driver. The department
         bases the rule on a law in which Congress told it to set “reasonable safety standards” for buses. An association of small bus companies says that the monitors cost too much and will force some
         companies to close. A group of crash survivors supports the rule. The president praises it in a speech. Leaders of the House and the Senate, where the other party holds narrow majorities, say
         that the department has gone further than Congress intended.""")},
     "parts": [
         _part("A", "Describe a power of Congress that its leaders could use to respond to the department's rule.",
               """Congress has the power to make laws, so it could pass a law that cancels the rule or states more exactly what bus safety standards the department may set.""",
               """Describes a power of Congress and how it would apply to the rule: passing a law that overturns or narrows the rule, including a resolution of disapproval; cutting or attaching conditions to the
               department's funds; or holding oversight hearings and calling officials to testify. Do not accept “checks and balances” or “Congress can veto the rule” with no power described."""),
         _part("B", "In the context of the scenario, explain how the president's position on the rule could affect Congress's use of the power described in part A.",
               """The president supports the rule and could veto a law that cancels it. Overriding a veto takes two-thirds of each house, and the opposing party has only narrow majorities, so the law would
               probably fail unless many members of the president's own party voted for it.""",
               """Explains a link between the president's support for the rule and the success of the action in part A. Accept a veto and the difficulty of an override with narrow majorities, a veto threat that leads Congress to
               bargain, or, for hearings, the president's use of public attention to defend the department. Do not accept “the president could veto it” with no effect on Congress."""),
         _part("C", "Explain how the association of small bus companies could try to change or stop the rule without going through Congress.",
               """The association could sue the department in federal court and argue that the rule goes beyond the authority that the law gave it. If a judge agreed, the court could block the rule, and the
               companies would not have to buy the monitors.""",
               """Names a way to act outside Congress and explains how it could change or stop the rule. Accept a lawsuit claiming that the department exceeded its authority, comments or meetings that press the department to
               revise the rule, or a public campaign aimed at the president or the department. Do not accept lobbying members of Congress.""")],
     "tips": ["Use the facts in the scenario. The narrow majorities matter in part B.", "“Explain” needs a because: say how one thing leads to the other."]},

    {"id": "quant-vetoes", "kind": "Quantitative Analysis", "title": "Presidential vetoes and overrides", "minutes": 20, "skill": "gov_presidency", "directions": SHORT_TIME,
     "stimulus": _table("Data", "Vetoes by presidents who took office from 1981 to 2021, and how many Congress overrode. “From” is the year of taking office. Pocket vetoes are included: the president leaves a bill unsigned after Congress has adjourned, and Congress cannot override. Trump's figures are for his first term. Source: U.S. Senate",
                        ["Name", "From", "Vetoes", "Overrides"], [(name, years[:4], n, over) for name, years, n, over in VETOES]),
     "parts": [
         _part("A", "Identify the president in the table who had the most vetoes overridden.",
               "Ronald Reagan had the most vetoes overridden: 9.",
               "Identifies Reagan. The number 9 is not required."),
         _part("B", "Describe a difference shown in the table between the three presidents who took office before 2001 and the four who took office in 2001 or later.",
               """The three presidents who took office before 2001 each vetoed far more bills than the four who came later. The earlier presidents issued 78, 44 and 37 vetoes, while none of the later ones
issued more than 13.""",
               """Describes a difference between the two groups that the table supports, such as more vetoes in total or for each president in the earlier group, or more overrides in total (12 against 6).
               Do not accept a statement about one president only, or a cause with no difference stated."""),
         _part("C", "Draw a conclusion about the power of the veto from the data on vetoes and overrides.",
               """A veto usually stands. Of the 206 vetoes in the table Congress overrode only 18, about 9 percent. An override needs two-thirds of both houses, and a pocket veto cannot be overridden at
all, so a president can usually stop a bill even when a majority of Congress wants it.""",
               """States a conclusion that goes beyond reading a number and rests on both columns, such as that overrides are rare and so the veto is a strong check, or that the veto has limits because
Congress did override some. Do not accept a repeated number with no conclusion."""),
         _part("D", "Explain how the data in the table illustrate the principle of checks and balances.",
               """Checks and balances means that each branch can limit the others. The vetoes show the president limiting Congress by rejecting bills it has passed, and the 18 overrides show Congress limiting the president
               in turn by making a bill law over an objection.""",
               """Explains checks and balances, or one branch's power to limit another, and connects it to the vetoes or the overrides in the table. Do not accept a definition with no link to the data, or a definition of federalism.""")],
     "tips": ["Part A wants one fact. Part C wants a judgment that the numbers support.", "In part D, name the two branches and say which one is checking the other."]},

    {"id": "scotus-scott-illinois", "kind": "SCOTUS Comparison", "title": "Scott v. Illinois and the right to a lawyer", "minutes": 20, "skill": "gov_liberties", "directions": SHORT_TIME,
     "stimulus": {"type": "passage", "title": "Scott v. Illinois (1979)", "text": _flat("""
         Aubrey Scott was charged in Illinois with shoplifting goods worth less than $150. He was poor and had no lawyer at his trial, which was held before a judge without a jury. The judge found him guilty and fined
         him $50. The state's law allowed a sentence of up to a year in jail, a fine of up to $500, or both, but Scott was not sent to jail.

         Scott argued that the state should have given him a lawyer because the offense could have led to jail. In a 5–4 decision the Supreme Court ruled against him. The majority said that the
         Constitution requires a state to appoint a lawyer for a poor defendant only when the defendant is actually sentenced to imprisonment. It said that being locked up is different in kind from paying
         a fine, and that a broader rule would cause confusion and impose large costs on the fifty states. Three of the four dissenting justices answered that the right should apply whenever the law allows
         imprisonment.""")},
     "parts": [
         _part("A", "Identify the constitutional right that is at issue in both Gideon v. Wainwright (1963) and Scott v. Illinois (1979).",
               "Both cases concern the Sixth Amendment right to the assistance of a lawyer, which applies to the states through the Fourteenth Amendment.",
               "Identifies the right to counsel, or to a lawyer. The number of the amendment is not required. Do not accept “the right to a fair trial” or the Fifth Amendment alone."),
         _part("B", "Explain how the facts of Gideon v. Wainwright and of Scott v. Illinois led the Court to different holdings.",
               """In Gideon a poor man was charged with a felony, breaking and entering, asked for a lawyer, was refused and was sentenced to five years in prison. The Court held that the state had to provide him with one,
               because a person who faces such a charge cannot be sure of a fair trial without a lawyer. Scott was also poor and had no lawyer, but he was only fined $50. Since he lost no liberty, the
               majority held that the state did not have to appoint a lawyer for him.""",
               """First point: gives relevant facts and the holding of Gideon: a poor defendant, charged with a felony in state court, was denied a lawyer and imprisoned, and the Court held that states must provide lawyers in such
               cases.""",
               """Second point: explains how the difference in facts led to the difference in holdings: Gideon was sent to prison, and Scott was only fined, so the Court did not extend the right to Scott. Do not accept “Gideon's
               crime was worse” with no link to imprisonment."""),
         _part("C", "Explain how the holding in Scott v. Illinois shows a limit on the way the Supreme Court has applied the Bill of Rights to the states.",
               """The Court has used the Fourteenth Amendment to make states obey most of the Bill of Rights, one right at a time. Scott shows that a right can be applied to the states and still have limits. States must provide
               lawyers to poor defendants who are jailed, but they remain free to try minor cases that end in a fine without paying for one.""",
               """Explains selective incorporation, or the idea that the Fourteenth Amendment makes rights binding on states, and connects it to the limit in Scott: states keep the choice of whether to supply lawyers when no one is
               imprisoned. Accept an answer in terms of federalism, if it says what is left to the states.""")],
     "tips": ["You are given the facts of Scott. The facts of the required case have to come from you.", "Part B is worth two points: one for Gideon itself and one for the comparison."]},

    _essay("argue-hard-to-pass", "Should it be hard to pass a law?", "gov_congress",
           """The Constitution makes it hard to pass a federal law. A bill needs a majority in both the House and the Senate and then the president's signature, or a two-thirds vote in both houses to override a veto.

           Develop an argument about whether this process serves the people of the United States well.

           Use at least one piece of evidence from one of these foundational documents: The Constitution of the United States; Federalist No. 10; Federalist No. 51.""",
           """Answers the prompt with a claim that can be defended and a reason that sets up the argument. Either side earns the point. Do not accept a sentence that only repeats the prompt or says that there are good points on
           both sides.""",
           """Gives one piece of specific evidence that supports the claim, or two pieces that are relevant but general. Specific means a particular argument, clause or event, not only the name of a document.""",
           """Gives two pieces of specific evidence that support the claim. One must come from a document in the list, and the other from a different foundational document or from course knowledge. The claim point must
           also be earned.""",
           """Explains how or why at least one piece of evidence supports the claim. Do not accept evidence that is followed by nothing but a restatement of the claim.""",
           """Describes an opposing or alternate view accurately and then rebuts or refutes it. You may grant part of the view, but you must then say why your claim still holds. The claim point must also
be earned. Do not accept a mention that “some people disagree.”""",
           """The Constitution's slow process for making laws serves the people well, because it forces lawmakers to win agreement across different groups and regions before they use the power of the national government over everyone.

           In Federalist No. 51 James Madison argued that each part of the government needs the means to resist the others. “Ambition must be made to counteract ambition,” he wrote. Dividing Congress into two houses that are elected
           in different ways, and giving the president a veto, puts that idea into practice. Members of the House answer to small districts every two years, senators answer to whole states every six years, and the president answers to the
           country. A bill that passes all three has been accepted by officials who have different voters to please. For this reason a proposal that is popular for a moment, or in only one part of the country, is less likely
           to become law, and people who would be harmed by it have several chances to be heard.

           Federalist No. 10 supports the same conclusion. Madison worried about a faction, a group driven by an interest that goes against the rights of others, and he feared most a faction that was also a majority. He expected a
           large republic to hold so many groups that no single one could easily rule. The hard path of a bill adds to this protection, because the groups must bargain with one another. The Civil Rights Act of 1964 shows
           that the process can still produce major change. Its supporters had to end a long filibuster in the Senate and win votes from both parties. The law that resulted had broad backing, which made it harder for a later
           Congress to undo.

           Critics answer that the process lets a minority block what most people want. The civil rights example has another side, since opponents had used the Senate's rules for decades to stop such laws while Black Americans were denied basic
           rights. This is a serious cost. Much of that delay, however, came from the filibuster, which is a rule of the Senate and is not in the Constitution. The Senate can change its rules without giving up the two houses or the veto. The
           constitutional steps by themselves ask for wide agreement, and they do not require that everyone agree.

           A quicker process would also let each new majority erase what the last one had done. The wait is worth it, because a law that has won over two houses and a president, all with different voters
           to answer to, is more likely to be accepted and to last.""",
           ["Pick one side. The points are for the argument, not for the position.",
            "The essay must name a listed document and use something that it says.",
            "Answer the other side. Describing it and moving on does not earn the last point."]),

    _essay("argue-life-tenure", "Life terms for federal judges", "gov_judiciary",
           """Under Article III of the Constitution, federal judges hold office “during good Behaviour,” which in practice means for life unless they resign, retire or are impeached and removed. Some people have proposed fixed terms for Supreme
           Court justices.

           Develop an argument about whether life terms for Supreme Court justices are consistent with a government based on the consent of the people.

           Use at least one piece of evidence from one of these foundational documents: The Constitution of the United States; Federalist No. 78; Brutus No. 1.""",
           """Answers the prompt with a claim that can be defended and a reason that sets up the argument. Either side earns the point. Do not accept a sentence that only repeats the prompt or says that judges are important.""",
           """Gives one piece of specific evidence that supports the claim, or two pieces that are relevant but general. Specific means a particular argument, clause, case or event, not only the name of a document.""",
           """Gives two pieces of specific evidence that support the claim. One must come from a document in the list, and the other from a different foundational document or from course knowledge. The claim point must also be earned.""",
           """Explains how or why at least one piece of evidence supports the claim. Do not accept evidence that is followed by nothing but a restatement of the claim.""",
           """Describes an opposing or alternate view accurately and then rebuts or refutes it. You may grant part of the view, but you must then say why your claim still holds. The claim point must also
be earned. Do not accept a mention that “some people disagree.”""",
           """Life terms for Supreme Court justices are not fully consistent with a government based on the consent of the people, because they let a few officials shape national policy for decades after the voters who had any part in choosing them have
           changed their minds. Long fixed terms would protect the independence of judges and keep a stronger link to the public.

           The Constitution gives the people only an indirect part in choosing justices. Under Article II the president nominates them and the Senate confirms them. That link can be enough when it is renewed often. The president
           faces the voters after four years and senators after six. A justice confirmed at fifty may serve for thirty years or more, and vacancies come by chance, so one president may appoint three justices in four years and another may appoint
           none. Consent that was given once, by voters of another generation, becomes weaker with time.

           This would matter less if the Court did little. In Marbury v. Madison in 1803, however, the Court claimed the power to strike down laws that conflict with the Constitution, and it has used that power on questions such as
           segregation and campaign spending. A decision that rests on the Constitution cannot be reversed by an ordinary law. Brutus No. 1 warned about power of this kind. Its author feared that the federal courts would swallow up
           the powers of the state courts, and that in a very large republic the people would know little about those who ruled them. A justice who holds great power and never has to be chosen again fits that fear closely.

           Alexander Hamilton gave the best answer to this argument in Federalist No. 78. He wrote that the judiciary has “neither FORCE nor WILL, but merely judgment,” and that nothing protects its
           independence so well as “permanency in office.” A judge who feared losing a job might bend to a president or a crowd, and unpopular people would lose the protection of the law. Hamilton is right
           that judges must not depend on winning favor. A single long term, perhaps of eighteen years, would meet his concern as well as a life term does, because a justice who cannot be reappointed has
           nobody to please. If the terms were staggered, every president would also make a similar number of appointments.

           Independence is a good reason to keep judges out of elections and to forbid any cut in their pay, but it does not require leaving the makeup of the Court to chance. Since the Constitution says
           “during good Behaviour,” a change would probably need an amendment. Ratifying one would give the people, through their states, a chance to consent to the rule themselves.""",
           ["Both sides can use Federalist No. 78: one as evidence, the other as the view to answer.",
            "Quote or restate what a document argues. Its title alone is not evidence."]),
]

ITEMS = {"apush": APUSH, "apworld": APWORLD, "apeuro": APEURO, "apgov": APGOV}
