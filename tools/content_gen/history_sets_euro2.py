"""More source sets for AP European History (see history_sets.py for the format), added in v3.20.0.

30 sets of three questions, so that with history_sets_euro.py a student has 54, three full tests of 18.
The primary texts were cut by script from Project Gutenberg and Avalon Project pages; the stretches they
come from are kept in tools/tests/data/eu2_sources.json, and a test finds every line of a passage there.
The pictures have their ledger in content/images/apeuro.json. Sources, dates and claims are listed in
docs/fact-checks/v320-hist-eu.md. A cut is marked "..."; words added by us stand in square brackets.
"""
from __future__ import annotations

from .history_sets import image, several, text

OURS = "Written for this app in the style of a modern historian"

# Phrases in quotation marks that are not in the set's own source.
OUTSIDE_QUOTES = ()

SETS = [
    # ------------------------------------------------------------------ Unit 1
    {
        "id": "machiavelli-hired-arms", "difficulty": "medium",
        "source": text(
            "Hired Soldiers",
            "The fact is, [mercenaries] have no other attraction or reason for keeping the field than a trifle of stipend, "
            "which is not sufficient to make them willing to die for you. ... [T]he ruin of Italy has been caused by nothing "
            "else than by resting all her hopes for many years on mercenaries, and although they formerly made some display "
            "and appeared valiant amongst themselves, yet when the foreigners came they showed what they were. Thus it was "
            "that Charles, King of France, was allowed to seize Italy with chalk in hand [without a fight]; and he who told "
            "us that our sins were the cause of it told the truth, but they were not the sins he imagined, but those which I "
            "have related.",
            "Niccolò Machiavelli, a former official of the Florentine republic, The Prince, written about 1513, translated "
            "from the Italian by W. K. Marriott, 1908"),
        "questions": [
            ("eu_renaissance", "causation",
             "The passage is best understood in the context of which development?",
             "Wars in which France and Spain fought over a divided Italy",
             [("The advance of the Ottoman Empire on the lands of Venice after the fall of Constantinople",
               "The Ottomans did take Venetian ports, but the invader named here is the king of France."),
              ("The quarrel between emperors and popes over who should appoint bishops",
               "That quarrel belongs to the eleventh and twelfth centuries. Nothing here concerns bishops."),
              ("The revolt of the Low Countries, which drew Spanish troops north out of Italy",
               "The Dutch Revolt began in the 1560s. Machiavelli died in 1527.")],
             "Charles VIII of France marched into Italy in 1494. Spain and the empire were drawn in, and for decades the "
             "Italian states, which had never united, were fought over by stronger monarchies."),
            ("eu_renaissance", "source_analysis",
             "Machiavelli had raised a militia of Florence's own subjects. It was routed in 1512, and he lost his post. How "
             "does this most likely bear on the passage?",
             "He had a personal reason to insist that hired troops were the real cause of defeat",
             [("He had learned from it that hired troops were the safer choice",
               "The passage says the reverse. It blames hired troops for the \"ruin of Italy.\""),
              ("He knew of hired captains only from his reading in Roman history, since Florence had never paid any",
               "Florence had long relied on them, and he had dealt with them as an official in the war against Pisa."),
              ("He wanted to show the city's new rulers that his own men had been well led",
               "He does not defend his militia here. He attacks soldiers who fight for pay.")],
             "The militia had been his project. A writer whose own remedy has just failed has reason to press the case "
             "against the older system, so his claim that nothing else ruined Italy should be read with care."),
            ("eu_renaissance", "source_analysis",
             "\"He who told us that our sins were the cause of it\" is the friar Savonarola. How does Machiavelli's own "
             "explanation differ from the friar's?",
             "He looks to mistakes that rulers made, and not to the anger of God",
             [("He blames the pope, whom Savonarola had defended as the protector of Italy",
               "Savonarola attacked Pope Alexander VI, who excommunicated him. This passage does not mention the pope."),
              ("He thinks that the disaster was bad luck, which no ruler could have prevented",
               "He names a cause that rulers could have removed: they put their hopes in mercenaries."),
              ("He denies that Italians did anything wrong and puts the whole blame on French cruelty",
               "He agrees that there were \"sins,\" but he means mistakes in policy. He says nothing of cruelty.")],
             "He keeps the preacher's word and changes its meaning. Judging politics by its own causes, apart from religion, "
             "is what readers have found new in The Prince."),
        ],
    },
    {
        "id": "perugino-keys", "difficulty": "medium",
        "source": image(
            "apeuro-perugino-keys", "A Fresco in the Sistine Chapel",
            "A wide painting of a large paved square. In front stands a row of about twenty men in long robes and short "
            "tunics of blue, gold, red and green. Near the middle a bearded man in a blue robe hands a gold key to an older "
            "man who kneels before him; a second, dark key hangs from it. The lines of the pavement run back from the men "
            "and draw together toward an eight-sided building with a golden dome. On each side of it stands a stone arch with "
            "three openings and columns, of the kind built in ancient Rome. Small figures stand and run in the square, and "
            "there are thin trees and blue hills in the distance.",
            "Pietro Perugino, Christ Giving the Keys to Saint Peter, 1481–1482. The chapel in Rome was built for Pope Sixtus "
            "IV."),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "Which feature of the fresco best shows what Italian painters had learned in the fifteenth century?",
             "The lines of the pavement run toward one point, so that a flat wall seems to have depth",
             [("The most important figures are painted larger than the rest, so that their rank is clear at a glance",
               "That was a medieval habit. Here size depends on distance, and the men in front are all about equal."),
              ("The colors were mixed with oil, which let the painter build them up in thin layers",
               "This is a fresco, painted on plaster. Oil painting had been perfected in the Low Countries."),
              ("The subject is taken from daily life, a new choice for the wall of a chapel",
               "The scene comes from the Gospel of Matthew. Most paintings for churches still showed such scenes.")],
             "Linear perspective was worked out in Florence in the early 1400s. The paving stones let the painter show it "
             "off: every line that runs into the distance heads for the door of the temple."),
            ("eu_renaissance", "source_analysis",
             "Sixtus IV most likely wanted this subject on the wall of his chapel because it",
             "showed the pope's power as a gift from Christ to Peter and those who came after him",
             [("placed the decisions of a church council above those of a pope",
               "Popes of the time were fighting that claim. The scene has one man receive the keys."),
              ("reminded worshippers that all of the apostles had been given equal power",
               "One apostle kneels and takes the keys, and the others look on."),
              ("honored the pagan emperors of Rome, whose temples the popes had set out to restore to worship",
               "The arches borrow the look of ancient Rome, but the scene is Christian and so was the pope's aim.")],
             "Popes claimed to be the heirs of Peter. A painting in which Christ hands over the keys of heaven, in a setting "
             "worthy of ancient Rome, put that claim before the cardinals who met there."),
            ("eu_reformation", "causation",
             "About forty years later, how did Martin Luther answer the claim that the fresco makes?",
             "He held that the keys were given to all Christians and not to Peter alone",
             [("He held that the keys had passed from Peter to the kings who protected the church",
               "Luther did ask princes to reform the church, but he gave them no inherited keys."),
              ("He held that the keys could be used only by a council of bishops that met without the pope",
               "Luther came to teach that councils could be wrong as well as popes."),
              ("He held that the keys had been lost when the churches of East and West parted",
               "The division of 1054 is not part of his case, which rests on what the Bible says.")],
             "In his Open Letter of 1520 Luther wrote that the keys belonged to the whole community of believers. From the "
             "same story he drew the priesthood of all believers, which left the pope no special power."),
        ],
    },
    {
        "id": "matsys-money-changer", "difficulty": "hard",
        "source": image(
            "apeuro-money-changer", "A Couple at Work",
            "A painting of a man and a woman seated side by side behind a table covered with green cloth. The man, in a "
            "fur-trimmed blue coat, holds a small pair of scales and picks a coin from a heap of gold coins. Beside the coins "
            "are nested weights, a pile of pearls on a dark cloth, rings on a roll of paper, a tall glass vessel and a small "
            "round mirror that reflects a window. The woman, in a red dress with a white head cloth, has a hand-painted book "
            "open in front of her at a picture of Mary and the child Jesus. She is turning a page, but her eyes are on the "
            "coins. Behind them are shelves with books, papers, a plate and a piece of fruit.",
            "Quentin Matsys, The Money Changer and His Wife, Antwerp, 1514. In the 1600s the picture carried a verse from "
            "Leviticus that calls for honest weights and measures."),
        "questions": [
            ("eu_renaissance", "causation",
             "Why was there so much work for people of this trade in Antwerp in 1514?",
             "Merchants from many countries met there and paid in many kinds of coin",
             [("The silver of Mexico and Peru was unloaded at its docks to be weighed and exchanged",
               "Spain conquered Mexico in 1521 and Peru in the 1530s, and the treasure was landed at Seville."),
              ("The popes had moved the banking of church taxes there from Italy",
               "Papal banking stayed largely with Italian houses. What drew money to Antwerp was trade."),
              ("The city's guilds had won the sole right to lend money to the princes of Europe",
               "Princes borrowed from great banking families such as the Fuggers of Augsburg, who were outsiders in Antwerp.")],
             "Portuguese spices, English cloth and German metals were sold in Antwerp, and in the first half of the 1500s it "
             "was the leading market of northern Europe. Trade on that scale needed exchange, credit and trusted weights."),
            ("eu_renaissance", "source_analysis",
             "The verse mentioned in the credit line best supports which reading of the picture?",
             "People may earn a living from money, but they must answer to God for how they do it",
             [("Handling money is a sin in itself, and no Christian should have any part in it",
               "The verse asks for fair weights. It takes it for granted that people will weigh and sell."),
              ("The customers of Antwerp can feel safe, because the city's officers inspect every scale",
               "The verse speaks of what God asks, not of what a city's officers check."),
              ("The wife should leave business to her husband and keep her mind on her prayers",
               "The verse is about weights and says nothing about the duties of a wife.")],
             "The verse, the scales and the open prayer book put honest dealing and religion on the same table. The picture "
             "warns its viewers, many of them merchants, more than it condemns their trade."),
            ("eu_renaissance", "causation",
             "How did the growth of a commercial class like this couple's most often affect the old elites of western Europe in "
             "the next hundred years?",
             "The richest merchants bought land and offices and married into noble families",
             [("Nobles lost their legal privileges as merchants took over the royal councils",
               "Noble privileges lasted in France until 1789, and nobles stayed at the center of most courts."),
              ("Nobles sold most of their estates and moved to the towns to live by trade and banking",
               "Land remained the basis of noble wealth and standing in most of Europe."),
              ("Merchants and nobles drew further apart, since rulers would not take merchants into their service",
               "Rulers needed money and trained men. In France they sold offices that could make a family noble.")],
             "Trade made new fortunes, but rank still came from land, titles and office. New families tried to join the old "
             "elite, and kings who needed money were glad to sell them the means."),
        ],
    },
    # ------------------------------------------------------------------ Unit 2
    {
        "id": "montaigne-barbarous", "difficulty": "hard",
        "source": text(
            "Who Is Barbarous?",
            "I find that there is nothing barbarous and savage in this nation, by anything that I can gather, excepting, that "
            "every one gives the title of barbarism to everything that is not in use in his own country. ... I conceive there "
            "is more barbarity in eating a man alive, than when he is dead; in tearing a body limb from limb by racks and "
            "torments, that is yet in perfect sense ... (as we have not only read, but lately seen, not amongst inveterate and "
            "mortal enemies, but among neighbours and fellow-citizens, and, which is worse, under colour of piety and "
            "religion), than to roast and eat him after he is dead.",
            "Michel de Montaigne, a French landowner and judge, \"Of Cannibals,\" in his Essays, 1580, translated by Charles "
            "Cotton, 1685. \"This nation\" is a people of the coast of Brazil who were said to eat their dead enemies."),
        "questions": [
            ("eu_reformation", "source_analysis",
             "What had Montaigne's French readers \"lately seen\"?",
             "Killing in the civil wars between Catholics and Protestants",
             [("The burning of Aztec and Inca priests by Spanish soldiers",
               "Montaigne condemns those conquests elsewhere, but the victims here are \"neighbours and fellow-citizens.\""),
              ("The slaughter of rebels in the German Peasants' War",
               "That was in 1525, before most of his readers were born, and in another country."),
              ("The expulsion of the Moriscos, the descendants of Spain's Muslims",
               "Spain expelled them from 1609 on, long after Montaigne wrote.")],
             "France was torn by religious wars from 1562 to 1598. In 1572, eight years before the Essays appeared, thousands "
             "of Protestants were murdered in Paris and other towns in the St. Bartholomew's Day massacre."),
            ("eu_renaissance", "source_analysis",
             "Montaigne most likely wrote about the people of Brazil in this way in order to",
             "make readers judge their own society by the standard they used on others",
             [("persuade the king to send missionaries and found a new French colony there",
               "He proposes no such plan. The passage turns back from Brazil to France."),
              ("prove that people who live without laws or Christianity are free from cruelty",
               "He does not say that they are free from it. He calls the French cruelties worse."),
              ("give merchants and sailors an exact report of a coast that he had explored",
               "He never crossed the Atlantic. He says that he gathered his facts from others.")],
             "The first sentence says that people call strange customs barbarous merely because they are strange. The rest "
             "holds up something worse that was done at home by people who called themselves pious."),
            ("eu_enlightenment", "source_analysis",
             "Which later writer came closest to using foreigners in the way that Montaigne does here?",
             "Montesquieu, whose invented Persian travelers comment on the customs of France",
             [("Thomas Hobbes, who pointed to American peoples to show how harsh life is without a government",
               "Hobbes used them as a warning. Montaigne uses them to shame his own country."),
              ("John Locke, who argued that land belongs to those who farm it and improve it",
               "That argument was used to take land from American peoples, not to criticize Europe."),
              ("Joseph de Maistre, who held that only throne and altar could keep men from violence",
               "De Maistre defended the old order in France after 1789. He did not judge it through foreign eyes.")],
             "The Persian Letters of 1721 let two visitors find Paris as strange as Paris would have found them. As in "
             "Montaigne, the outsider's view makes the familiar look odd and open to question."),
        ],
    },
    {
        "id": "knox-first-blast", "difficulty": "hard",
        "source": text(
            "A Trumpet Blast from Geneva",
            "To promote a woman to beare rule, superioritie, dominion or empire aboue any realme, nation, or citie, is "
            "repugnant to nature, contumelie [an insult] to God, a thing most contrarious to his reueled will and approued "
            "ordinance, and finallie it is the subuersion of good order, of all equitie and iustice. ... The insolent ioy, the "
            "bonefiers, and banketing which were in london and els where in England, when that cursed Iesabell was proclaimed "
            "qwene, did witnesse to my hart, that men were becomen more then enraged.",
            "John Knox, a Scottish Protestant in exile, The First Blast of the Trumpet Against the Monstrous Regiment [rule] "
            "of Women, Geneva, 1558 (original spelling: \"ioy\" is \"joy,\" \"reueled\" is \"revealed\"). Jezebel was a queen in "
            "the Bible who persecuted the prophets."),
        "questions": [
            ("eu_reformation", "source_analysis",
             "The queen whom Knox calls \"that cursed Iesabell\" was most likely",
             "Mary I, who had brought England back to the Catholic Church",
             [("Catherine of Aragon, who would not accept the end of her marriage to Henry VIII",
               "She became queen in 1509, when all of England was Catholic, and she died in 1536."),
              ("Anne Boleyn, whose marriage to the king had led to the break with Rome",
               "Protestants looked back on her as a friend. She had been dead since 1536."),
              ("Mary of Guise, who governed Scotland for her young daughter",
               "Knox attacks her rule too, but the bonfires that he recalls were in London.")],
             "Mary I took the throne in 1553 to loud rejoicing in London. She restored the old faith and had almost three "
             "hundred Protestants burned, and hundreds more, Knox among them, went abroad."),
            ("eu_reformation", "causation",
             "Within a year the book had become an embarrassment to the Protestants themselves. What had happened?",
             "A Protestant woman had come to the throne of England, and she took offense at it",
             [("The city of Geneva had elected women to its ruling council",
               "No woman sat in the councils of Geneva. Its pastors and magistrates were all men."),
              ("The English Parliament had passed a law that kept women from the throne",
               "No such law was passed, and it would have pleased Knox."),
              ("Most of Knox's followers in Scotland had gone back to the Catholic Church",
               "The movement in Scotland was growing. Its parliament rejected the pope's authority in 1560.")],
             "Elizabeth I became queen in November 1558. She was the best hope of the Protestant cause, but Knox had just "
             "declared her rule an insult to God, and she would not let him cross England."),
            ("eu_reformation", "source_analysis",
             "Knox went on to urge that such rulers be removed. In this he stood closest to",
             "French Calvinists who argued that a people might resist a ruler who made war on true religion",
             [("Lutherans of the 1520s who taught that Christians must bear with an unjust prince",
               "Luther at first allowed no armed resistance to a lawful ruler. Knox calls for just that."),
              ("humanists who wrote in defense of the learning and ability of women",
               "Some humanists did praise learned women. Knox argues from women's unfitness to rule."),
              ("French officials who put civil peace above the unity of religion",
               "These politiques, as they were called, wanted rival faiths to live under a strong king.")],
             "Calvinists often lived under rulers who persecuted them, and some worked out a right to resist. The Huguenot "
             "writers of the 1570s made that case at length after the St. Bartholomew's Day massacre."),
        ],
    },
    {
        "id": "two-churches", "difficulty": "easy",
        "source": several("Art and the Church in the Low Countries", [
            image("apeuro-rubens-cross", "Source 1",
                  "A tall, dark painting. A nearly naked man, his arms stretched up and nailed to a wooden cross, is being "
                  "hauled upright on a slant that crosses the whole picture. Strong light falls on his pale body, and he looks "
                  "up to the sky. Eight or nine men, some half naked with bulging muscles and one in armor, push, pull on a "
                  "rope and strain under the weight. A paper nailed above his head is lettered in Hebrew, Greek and Latin. "
                  "Leaves and rocks fill the background, and a dog stands in the lower corner.",
                  "Peter Paul Rubens, The Raising of the Cross, middle panel, painted for the high altar of a church in "
                  "Antwerp, 1610–1611. The panel is about 15 feet tall."),
            image("apeuro-dutch-church", "Source 2",
                  "A painting of the inside of a large old church, seen from low down. The walls, round columns and pointed "
                  "arches are plain white, with no pictures or statues, and daylight fills the space under a wooden roof. A "
                  "preacher stands in a wooden pulpit fixed to a column. Men and women in black sit on benches and on the "
                  "floor and face him. The rest of the gray stone floor is empty except for a large tomb and a box of plain "
                  "wooden seats.",
                  "Pieter Saenredam, The Church of Saint Odulphus at Assendelft, Dutch Republic, 1649. The church was built "
                  "for Catholic worship before the Reformation."),
        ]),
        "questions": [
            ("eu_reformation", "source_analysis",
             "Which aim best explains the style of Source 1?",
             "To stir worshippers' feelings and strengthen their Catholic faith",
             [("To bring back the calm balance of the painting of the early Renaissance",
               "The slant of the cross and the straining bodies break that balance on purpose."),
              ("To supply merchants with pictures small enough to hang in a house",
               "It was painted for a high altar and stands about 15 feet tall."),
              ("To show ordinary working life as it was, without a religious meaning",
               "The men are working hard, but at the crucifixion of Jesus, the central event of the Christian faith.")],
             "This is the Baroque style: strong light, movement and bodies that seem to push out of the picture. After the "
             "Council of Trent, Catholic patrons paid for art that would teach believers and move them."),
            ("eu_reformation", "source_analysis",
             "The plain walls in Source 2 reflect most directly the belief that",
             "pictures and statues in a church tempt people to worship them in place of God",
             [("a church's treasure should be sold and the money sent to the pope in Rome",
               "The people in the picture had rejected the pope's authority."),
              ("believers have no need to gather, since each can find God alone in nature",
               "The picture shows them gathered to hear a sermon, which was the center of the service."),
              ("painting is a sinful trade that a Christian state ought to forbid",
               "Calvinists objected to images used in worship. The Dutch bought pictures for their homes in great numbers.")],
             "Calvin read the commandment against carved images strictly. Old churches taken over by Calvinists lost their altars "
             "and statues, the walls were whitewashed, and the pulpit became the point of the room."),
            ("eu_absolutism", "causation",
             "Antwerp and Assendelft are less than a hundred miles apart. What best explains why their churches had become so "
             "different by the time of these paintings?",
             "The revolt against Spain had split the region into two states with different public churches",
             [("The Peace of Augsburg had let every town in the region choose its own faith",
               "That treaty gave the choice to the princes of the empire, not to towns, and it did not settle the Low Countries."),
              ("The north had become too poor to decorate its churches, while Antwerp's trade had grown",
               "It was the other way round. Amsterdam boomed, and Antwerp's trade had shrunk."),
              ("Spain had moved the art of the northern churches to Antwerp when it made peace with the Dutch",
               "No such transfer took place. The paintings of the north were destroyed, sold or stored.")],
             "Spanish armies took Antwerp back in 1585, and Catholic worship returned. The northern provinces held out, and "
             "Spain recognized their independence in 1648. Their public church was Calvinist."),
        ],
    },
    # ------------------------------------------------------------------ Unit 3
    {
        "id": "la-bruyere-peasants", "difficulty": "medium",
        "source": text(
            "Animals in the Fields",
            "Certain wild animals, male and female, are scattered over the country, dark, livid, and quite tanned by the sun, "
            "who are chained, as it were, to the land they are always digging and turning up and down with an unwearied "
            "stubbornness; their voice is somewhat articulate, and when they stand erect they discover [reveal] a human face, "
            "and, indeed, are men. At night they retire to their burrows, where they live on black bread, water, and roots; "
            "they spare other men the trouble of sowing, tilling the ground, and reaping for their sustenance, and, "
            "therefore, deserve not to be in want of that bread they sow themselves.",
            "Jean de La Bruyère, a writer who lived in the household of a French prince, Characters, first published in 1688, "
            "translated from the French by Henri Van Laun, 1885"),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "La Bruyère most likely begins by calling peasants \"wild animals\" in order to",
             "startle well-off readers, who then find that these are people like themselves",
             [("show that country people lacked the reason to manage their own affairs",
               "He ends by saying that they \"are men\" and that they deserve the bread they grow."),
              ("amuse the court with a comic picture of clumsy village manners",
               "Comedies did mock peasants, but the end of the passage is a complaint and not a joke."),
              ("warn landowners that the peasants were armed and ready to rebel against them",
               "He describes endless work and poor food. Nothing in the passage threatens a rising.")],
             "The reader of 1688 was rich enough to buy books and ate bread that others had sown. The description starts from "
             "what such a reader saw from a carriage and ends with what he owed."),
            ("eu_absolutism", "causation",
             "Which fact about France under Louis XIV best helps to explain the poverty that La Bruyère describes?",
             "The main direct tax fell on peasants, and the king's wars pushed it up",
             [("Nobles had to pay the largest share of the royal taxes and had no money left for wages",
               "Nobles were free of the main direct tax, the taille. Those without privileges paid it."),
              ("Landlords had fenced in most of the country's farmland for sheep and driven the farmers out",
               "That is closer to parts of England. These peasants are still digging the land."),
              ("Cheap grain from Russia had driven French farmers' prices down",
               "Russian grain reached western Europe in quantity only much later, above all in the 1800s.")],
             "Louis XIV was at war for much of his reign, and his armies grew to hundreds of thousands of men. Those who could "
             "buy or claim an exemption did not pay, so the burden came down on the villages."),
            ("eu_absolutism", "source_analysis",
             "La Bruyère says that peasants were \"chained, as it were, to the land.\" In which country was this closest to "
             "being true in law at the time?",
             "Russia, where a code of 1649 had bound peasants to their lords' estates",
             [("England, where acts of enclosure had made serfs of free villagers",
               "Enclosure took land from villagers. It did not bind them to a lord, and serfdom had long since faded there."),
              ("Sweden, where peasants belonged to the nobles and had no voice in the assembly",
               "Swedish peasants were free, and those who farmed their own or crown land sent members to the assembly."),
              ("The Dutch Republic, where farm families were tied to the estates of city merchants",
               "Dutch farmers were free, and many worked for the market on land that they owned or rented.")],
             "In western Europe most peasants were free in law, however poor. In Russia, and in much of central and eastern "
             "Europe, they could not leave the estate, and lords claimed their labor."),
        ],
    },
    {
        "id": "beard-print", "difficulty": "easy",
        "source": image(
            "apeuro-beard-print", "The Barber and the Old Believer",
            "A brightly colored woodcut of two men. On the right a man in a black three-cornered hat, a short red coat with "
            "buttons, blue breeches, stockings and an apron holds up a large pair of scissors and grips the beard of the other "
            "man. On the left a bearded man in a long purple robe, a green cloak and boots raises one hand. He carries a "
            "walking stick. Two blocks of Russian words stand above the men, and a flowering plant grows beside them.",
            "Russian popular print, 1700s. The words say: \"The barber wants to cut the Old Believer's beard. 'Listen, barber, "
            "I do not want my beard cut. Watch out, I will soon call the guard on you.'\" Old Believers had rejected changes "
            "made in the Russian church in the 1600s."),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "The scene in the print is best understood in the context of which policy?",
             "Peter the Great's orders that Russians take up the dress and manners of western Europe",
             [("Ivan the Terrible's use of armed riders to terrify the great nobles",
               "Ivan's terror belongs to the 1560s. The barber's coat and hat are of the 1700s."),
              ("Catherine the Great's invitation to foreign craftsmen to settle in Russia as free farmers",
               "She did invite settlers, but they were promised their own customs. They did not shave Russians."),
              ("Alexander II's reforms, which ended serfdom and set up local councils",
               "Those came in the 1860s and had nothing to do with beards.")],
             "Peter came home from western Europe in 1698 and began to cut off his nobles' beards. Townsmen who wished to keep "
             "theirs had to pay a tax. The barber in the print wears the new style, and his customer the old."),
            ("eu_absolutism", "causation",
             "Why did many Old Believers refuse, as the man in the print does?",
             "They saw the beard as part of the true customs of their faith",
             [("They wished to be taken for nobles, who alone had the right to a beard",
               "Nobles were the first to be shaved, since they served at court and in the army."),
              ("They blamed foreign barbers for carrying plague from town to town",
               "The print says nothing of sickness, and the quarrel was about custom and religion."),
              ("They had sworn to stay unshaven until Russia had won its war with Sweden",
               "There was no such oath. Old Believers kept their beards long after that war was over.")],
             "They had left the official church in the 1600s because its rituals had been changed. To them the tsar's western "
             "fashions were one more attack on old and holy ways."),
            ("eu_absolutism", "source_analysis",
             "Which other step served the same purpose as the policy behind this print?",
             "Building a new capital on the Baltic Sea in the style of western cities",
             [("Binding peasants to the land in the law code of 1649",
               "That made Russian society less like that of western Europe, where serfdom had mostly ended."),
              ("Freeing nobles from the duty of serving the state in 1762",
               "This undid a rule that the tsar had enforced. He made nobles serve for life."),
              ("Restoring the office of patriarch, so that the church could govern itself",
               "The tsar did the opposite and put the church under a council named by the state.")],
             "St. Petersburg, founded in 1703, faced the sea routes to the west. Like the new clothes, it was meant to change "
             "how the elite lived and to show Europe that Russia had become a power."),
        ],
    },
    {
        "id": "bill-of-rights", "difficulty": "medium",
        "source": text(
            "Parliament Declares",
            "[T]he said Lords Spiritual and Temporal and Commons ... do in the first place (as their ancestors in like case have "
            "usually done) for the vindicating and asserting their ancient rights and liberties declare\n\n"
            "That the pretended power of suspending the laws or the execution of laws by regal authority without consent of "
            "Parliament is illegal; ...\n\n"
            "That levying money for or to the use of the Crown by pretence of prerogative, without grant of Parliament, for "
            "longer time, or in other manner than the same is or shall be granted, is illegal; ...\n\n"
            "That the raising or keeping a standing army within the kingdom in time of peace, unless it be with consent of "
            "Parliament, is against law.",
            "English Bill of Rights, 1689, drawn up by the Parliament that offered the crown to William and Mary"),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "Why did the authors most likely speak of \"ancient rights\" and of what \"their ancestors\" had done?",
             "To present the change of rulers as a defense of old law and not as a rebellion",
             [("To claim that Parliament had chosen every English king since the Middle Ages",
               "The crown had passed by inheritance. The text claims rights for Parliament, not a power to elect kings."),
              ("To win over the followers of James II by promising that he could return",
               "The declaration treats his acts as crimes and goes with an offer of the crown to others."),
              ("To argue that all people are born equal and may set up a new kind of government",
               "That is closer to 1776 or 1789. This text appeals to English law and custom.")],
             "Parliament was replacing a lawful king who was still alive. To say that he had broken the law, and that they "
             "were only restoring it, made a risky act look respectable."),
            ("eu_absolutism", "causation",
             "The first complaint, about \"suspending the laws,\" was aimed most directly at which action?",
             "James II had set aside the laws against Catholics on his own authority",
             [("Charles I had governed for eleven years without calling a Parliament",
               "He did, from 1629 to 1640, but the complaint is about laws set aside in the reign just ended."),
              ("Oliver Cromwell had sent soldiers to turn the members of Parliament out",
               "That was in 1653, under a republic. The text speaks of \"regal authority,\" the power of a king."),
              ("William of Orange had landed in England at the head of a Dutch army",
               "He had, at the request of leading Englishmen. This is the man whom Parliament chose.")],
             "James, a Catholic, claimed the power to suspend acts of Parliament and used it in 1687 to lift the penalties on "
             "Catholics and Protestant dissenters. To his critics the method was as alarming as the aim."),
            ("eu_absolutism", "causation",
             "Which group gained the most political power from the settlement of which this document was a part?",
             "The landowners and rich families whose members sat in Parliament",
             [("The working people of the towns, who could now vote for the House of Commons",
               "The right to vote hardly changed. Most men got it only in the nineteenth century."),
              ("The Catholic minority, whose right to hold office was now protected by law",
               "The settlement was Protestant. Catholics were barred from the throne and kept out of office."),
              ("The officers of the army, who no longer had to answer to the king or to Parliament",
               "The document puts a peacetime army under Parliament's control.")],
             "Taxes, laws and the army now depended on Parliament, and Parliament was in the hands of the propertied. England "
             "had moved away from absolute monarchy without coming near democracy."),
        ],
    },
    # ------------------------------------------------------------------ Unit 4
    {
        "id": "harvey-heart", "difficulty": "hard",
        "source": text(
            "To the King, on the Heart",
            "The heart of animals is the foundation of their life, the sovereign of everything within them, the sun of their "
            "microcosm, that upon which all growth depends, from which all power proceeds. The King, in like manner, is the "
            "foundation of his kingdom, the sun of the world around him, the heart of the republic, the fountain whence all "
            "power, all grace doth flow. What I have here written of the motions of the heart I am the more emboldened to "
            "present to your Majesty, according to the custom of the present age, because almost all things human are done "
            "after human examples, and many things in a King are after the pattern of the heart.",
            "William Harvey, physician to King Charles I of England, dedication of his book on the motion of the heart and "
            "blood, 1628, translated from the Latin by Robert Willis, 1847"),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "The picture of the king that Harvey draws agrees best with which idea of the time?",
             "All power in a kingdom comes down from its monarch, as the king's supporters claimed",
             [("A king holds his power in trust from the people, who may take it back",
               "In the dedication power flows out from the king. Nothing flows to him from his subjects."),
              ("A king shares the making of laws with a parliament that speaks for the nation",
               "Members of Parliament said so in 1628. Harvey names one source of \"all power\" and no partner."),
              ("A king should be judged by results and may lie or break his word if he must",
               "That is the advice of Machiavelli. Harvey writes of grace and says nothing of deceit.")],
             "Calling the king the sun and \"the fountain whence all power\" flows was the language of divine-right monarchy. In "
             "the very year of this book Charles I was in open conflict with Parliament over his powers."),
            ("eu_enlightenment", "source_analysis",
             "Which phrase best shows that an older view of nature still shaped the way Harvey wrote?",
             "\"the sun of their microcosm\"",
             [("\"the custom of the present age\"",
               "This refers to the habit of dedicating a book to a patron. It says nothing about nature."),
              ("\"the motions of the heart\"",
               "This names the subject of his research, which he settled by looking and measuring."),
              ("\"the foundation of his kingdom\"",
               "This is a claim about politics. It is not a view of how nature works.")],
             "Microcosm means little world. The idea that the human body mirrors the order of the universe was ancient, and "
             "many of the new scientists went on using it beside experiment."),
            ("eu_enlightenment", "causation",
             "The book itself overturned the teaching of Galen, an ancient Greek physician. Which step in Harvey's work did "
             "most to bring this about?",
             "He worked out how much blood the heart must pump and found it far too much for the body to make afresh",
             [("He looked at the blood through a microscope and saw it pass from arteries to veins",
               "Those small vessels were first seen in 1661, after his death. He had to infer that they existed."),
              ("He compared the oldest copies of Galen's works and removed the errors of later scribes",
               "That is the method of the humanists. Harvey corrected Galen himself, from bodies and not from books."),
              ("He proved by reason alone, with no use of animals, that the body is a machine",
               "This is closer to Descartes. Harvey cut open and watched the hearts of many living animals.")],
             "Galen taught that the liver kept making blood and that the body used it up. Harvey's sums showed that this was "
             "impossible, so the same blood must go round. Measurement had beaten authority."),
        ],
    },
]
