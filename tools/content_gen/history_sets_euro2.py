"""More source sets for AP European History (see history_sets.py for the format), added in v3.20.0.

30 sets of three questions, so that with history_sets_euro.py a student has 54, three full tests of 18.
The primary texts were cut by script from Project Gutenberg and Avalon Project pages; the stretches they
come from are kept in tools/tests/data/eu2_sources.json, and a test finds every line of a passage there.
The pictures have their ledger in content/images/apeuro.json. Sources, dates and claims are listed in
docs/fact-checks/v320-hist-eu.md. A cut is marked "..."; words added by us stand in square brackets.
"""
from __future__ import annotations

from . import history_maps as M
from .history_sets import figure, image, several, table, text

OURS = "Written for this app in the style of a modern historian"

# The names printed on the map of 1648: all but those of the two states asked about.
NAMED_1648 = ("British kingdoms", "France", "Portugal", "Spain and its lands", "Austrian Habsburg lands", "Sweden", "Denmark-Norway",
              "Poland-Lithuania", "Russia", "Smaller German states", "Venice", "Ottoman Empire")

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
             "He had a personal reason to insist that hired troops were the real cause of Italy's ruin",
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
            "man who kneels before him; a second, dark key hangs from it. The pavement is a grid of large squares that look "
            "smaller the farther away they are. Far behind the men, in the middle, stands an eight-sided building with a golden "
            "dome. On each side of it stands a stone arch with "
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
             "He held that the keys belonged to the whole community of believers",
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
             "Elizabeth I had become queen of England, and she took offense at it",
             [("The city of Geneva had elected women to its ruling council",
               "No woman sat in the councils of Geneva. Its pastors and magistrates were all men."),
              ("The English Parliament had passed a law that kept women from the throne",
               "No such law was passed, and it would have pleased Knox."),
              ("Most of Knox's followers in Scotland had gone back to the Catholic Church",
               "The movement in Scotland was growing. Its parliament rejected the pope's authority in 1560.")],
             "Elizabeth, a Protestant, came to the throne in November 1558. She was the best hope of the cause, but Knox had just "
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
                  "A painting of the inside of a large old church, seen from low down. The walls, round columns and arches are "
                  "white and bare, except for two small, dark, diamond-shaped shields on the right, and daylight fills the space under "
                  "a wooden roof. A "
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
            "buttons, blue breeches, stockings and an apron holds up a large pair of scissors and grips the long, pale blue "
            "beard of the other man, who stands on the left in a long purple robe, a green cloak and boots, raising one hand. He carries a "
            "walking stick. Two blocks of Russian words stand above the men, and a flowering plant grows beside them.",
            "Russian popular print, 1700s. The words say: \"The barber wants to cut the schismatic's beard. 'Listen, barber, "
            "I do not want my beard cut. Watch out, I will soon call the guard on you.'\" Schismatic was the hostile "
            "name for an Old Believer, one who rejected the changes made in the Russian church in the 1600s."),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "The scene in the print is best understood in the context of which policy?",
             "Peter the Great's orders that Russians take up the dress and manners of western Europe",
             [("Ivan the Terrible's use of armed riders to terrify the great nobles",
               "Ivan's terror belongs to the 1560s. The barber's coat and hat are of the 1700s."),
              ("Catherine the Great's invitation to foreign families to come and farm in Russia",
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
             [("Taking part in the division of Poland in 1772",
               "This won land for Catherine the Great. It did not set out to change how Russians lived."),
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
             "James II had set aside laws against Catholics and dissenters by himself",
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
    {
        "id": "wright-air-pump", "difficulty": "medium",
        "source": image(
            "apeuro-air-pump", "An Experiment by Candlelight",
            "A dark room lit by one bright light on a table. Behind the table a man with long gray hair and a red robe looks "
            "straight out of the picture. He holds up his hand to a valve on top of a large glass globe, in which a white bird "
            "lies with one wing spread. Around the table are men, a young couple and several children, all in good clothes. A girl hides her eyes "
            "with her hand while a man puts an arm round her and points up at the bird; a smaller girl looks up with a "
            "worried face. One man watches closely with a watch in his hand, another sits deep in thought, and a young couple "
            "look at each other. At the window a boy handles a birdcage, and the moon shows through the clouds.",
            "Joseph Wright of Derby, An Experiment on a Bird in the Air Pump, England, 1768. The pump draws the air out of "
            "the glass."),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "The scene is best understood in the context of which development?",
             "Lectures and shows that carried the new science to a public outside the universities",
             [("Laws that closed private laboratories because rulers feared what they might discover",
               "Most rulers of the time were proud to support science. Several paid for academies."),
              ("The opening of the Royal Society to women and children as full members",
               "The society admitted no women as fellows until 1945. They learned about science in rooms like this one."),
              ("A turn away from experiment toward reasoning from ancient books",
               "The picture shows an experiment being made in front of witnesses.")],
             "By the 1760s lecturers traveled through Britain with air pumps and other instruments. Families paid to watch, "
             "and knowledge became part of polite life. Coffeehouses, books and societies did the same work."),
            ("eu_enlightenment", "source_analysis",
             "Painters had long used a single hidden light for scenes from the life of Jesus. By using one here, Wright most "
             "likely suggested that",
             "an experiment could inspire the kind of wonder once kept for religious scenes",
             [("no one could be a man of science and also a believing Christian",
               "Many men of science were devout. The picture borrows from religious art and does not attack belief."),
              ("the lecturer was a swindler who fooled people with tricks of light",
               "The pump is a real instrument, shown with care, and the guests are watching a true effect."),
              ("painters ought to give up modern subjects and go back to the stories of the Bible",
               "He was painting a modern subject himself, on a canvas about six feet high.")],
             "The light falls on faces gathered around a table, as it might around a manger. What they look at is a glass "
             "globe. The picture treats finding out about nature as a serious, almost sacred, event."),
            ("eu_revolution", "source_analysis",
             "The feelings of the two girls point toward which movement that grew strong in the decades after 1768?",
             "Romanticism, which trusted emotion as a guide to truth beside reason",
             [("Neoclassicism, which took its calm and its clear outlines from ancient art",
               "Neoclassical painters were rising in these years, but they prized control of the feelings."),
              ("Liberalism, which asked for free trade and for government by consent",
               "Liberals argued about rights and markets. The girls raise a question about feeling and not about government."),
              ("Positivism, which held that only science gives sure knowledge",
               "Positivism came later, in the 1800s, and it would side with the lecturer, not with the girls.")],
             "The man with the watch measures, and the girls grieve for the bird. Romantic writers would ask what is lost when "
             "nature is only an object of study. Wright leaves the question open."),
        ],
    },
    {
        "id": "five-cities", "difficulty": "medium",
        "source": table(
            "Estimated number of people in five cities, in thousands. Source: Jan de Vries, European Urbanization, 1500–1800, 1984.",
            ["City", "1600", "1700", "1800"],
            [["London", 200, 575, 865], ["Amsterdam", 65, 200, 217], ["Berlin", 25, 55, 150], ["Vienna", 50, 114, 231],
             ["Seville", 90, 96, 96]]),
        "questions": [
            ("eu_enlightenment", "causation",
             "From the 1670s to the 1790s the records of London show more burials than baptisms in nearly every year. Which "
             "development best explains the growth in the table?",
             "Young people left villages that needed fewer hands and came to look for work",
             [("Sewers and clean water made the city healthier than the countryside around it",
               "Those came in the later 1800s. If the city had been healthy, baptisms would have outrun burials."),
              ("Laws moved families from crowded farming counties to the capital",
               "No law did this. In fact the poor laws made it hard for poor families to settle in a new place."),
              ("Londoners began to marry earlier and to have larger families than other English people",
               "A baby boom would show up as more baptisms than burials, and the records show the reverse.")],
             "Crowded cities killed more people than were born in them, so they grew only by drawing in newcomers. Better "
             "farming fed more people with fewer hands, and wages and hopes were higher in town."),
            ("eu_absolutism", "causation",
             "Which explanation best fits the growth of both Berlin and Vienna?",
             "Rulers built up capitals for their courts and troops as their states gained power",
             [("Ships from overseas colonies brought sugar and tobacco to the docks of both cities",
               "Neither is a seaport, and neither state had a sugar colony. That fits London or Nantes."),
              ("Both were free cities that ruled themselves, which drew merchants from abroad",
               "Both were capitals of strong rulers. Free cities such as Frankfurt grew more slowly."),
              ("Steam engines drew cotton mills and thousands of mill workers to both before 1750",
               "Steam power did not drive cotton mills anywhere until the 1780s, and Prussia and Austria took it up later.")],
             "Prussia became a great power in this period, and Berlin held a large garrison and a growing civil service. Vienna "
             "was the seat of the Habsburg court, and its lands and its share of nobles and officials grew after 1683."),
            ("eu_revolution", "causation",
             "The difference between Amsterdam and London after 1700 best reflects which change?",
             "Britain took over from the Dutch Republic as the leader of world trade",
             [("Spain reconquered the Dutch Republic and closed its harbors to foreign ships",
               "Spain had recognized Dutch independence in 1648 and never took it back."),
              ("Dutch merchants chose to leave the sea and put their money into farming",
               "They went on trading, and they lent heavily abroad. They were outgrown by a larger rival."),
              ("The opening of a new sea route to Asia left the Dutch without a share of the spice trade",
               "Both nations had used the route around Africa since about 1600, and the Dutch held the spice islands.")],
             "Britain had more people, a stronger navy and a wider empire. Amsterdam stayed rich but hardly grew, and by 1800 "
             "London was the center of trade and finance that Amsterdam had been in 1650."),
        ],
    },
    # ------------------------------------------------------------------ Unit 5
    {
        "id": "three-orders-print", "difficulty": "easy",
        "source": image(
            "apeuro-three-orders", "A Game for Two Riders",
            "A colored print. An old, bearded man in a torn shirt bends forward and leans on a hoe. Two smiling men ride on "
            "his back. The first wears a purple coat, a white wig and a gold cross on a ribbon. The second has a hat with tall "
            "white feathers, a lace collar, a red and blue suit and a long sword. Papers with writing hang from the pocket of "
            "the man with the cross and from the pocket of the old man. At their feet birds peck at seed, and two rabbits eat "
            "a cabbage. The French words under the picture read A FAUT ESPERER Q'EU'S JEU LA FINIRA BEN TOT.",
            "French print, 1789. The words mean \"Let us hope that this game will soon be over.\" The old man's papers name "
            "taxes, the tithe, forced labor and militia service."),
        "questions": [
            ("eu_revolution", "source_analysis",
             "The print was most likely made to influence which debate?",
             "Whether clergy and nobles should stay free of the main taxes",
             [("Whether the king should be tried for betraying the nation",
               "That debate came in 1792, after the fall of the monarchy. No king appears here."),
              ("Whether France should end slavery in its Caribbean colonies",
               "That was argued about in these years too, but the burden shown here is carried by a French peasant."),
              ("Whether France should pay for a war to help the American colonists",
               "France had joined that war in 1778. Its cost was one reason why the king was short of money by 1789.")],
             "The Estates-General met in 1789 because the king needed money. The First and Second Estates paid little, "
             "and the Third, here a peasant, carried the state, the church and the nobles."),
            ("eu_revolution", "source_analysis",
             "What do the rabbits and birds add to the message of the print?",
             "They recall that only lords could hunt, so farmers had to watch game eat their crops",
             [("They show that the countryside had become rich and full of food by 1789",
               "The harvest of 1788 had failed, and bread was dear. The old man's shirt is torn."),
              ("They stand for the foreign armies that had crossed into France",
               "France was at peace with its neighbors in 1789. War began in 1792."),
              ("They suggest that peasants had left their fields to argue about politics",
               "The old man holds a hoe. The point is that he works and others eat.")],
             "Hunting rights were among the privileges that peasants hated most. Many of the lists of complaints drawn up in "
             "1789 ask to be allowed to kill the rabbits and pigeons that ate the harvest."),
            ("eu_revolution", "causation",
             "Which step by the National Assembly did most to end the \"game\" that the print attacks?",
             "The decrees of August 1789, which ended feudal rights and the tithe",
             [("The Civil Constitution of 1790, which made priests officials paid by the state",
               "This changed the church. The tithe had already been ended the year before."),
              ("The division of France into departments of roughly equal size",
               "This made government more uniform. It did not lift dues or taxes from anyone's back."),
              ("The Constitution of 1791, which gave the vote to men who paid a certain amount of tax",
               "This shut poorer men out of voting. Their old dues had been dealt with before it.")],
             "Peasants had been attacking castles since July. On the night of August 4 nobles and clergy stood up to renounce "
             "their privileges, and the Assembly declared that it was abolishing the feudal system."),
        ],
    },
    {
        "id": "terror-debate", "difficulty": "hard",
        "source": several("Why the Terror?", [
            text("Source 1",
                 "Nobody in 1789 planned the Terror. It came out of the spring of 1793. France was at war with most of its "
                 "neighbors, one of its best generals had gone over to the Austrians, and peasants in the Vendée had risen "
                 "against the draft. Bread was dear in Paris. The Convention met each danger with a new power: watch "
                 "committees, a revolutionary court, a limit on prices. These were the acts of frightened men who thought they "
                 "were losing. When the armies won, the same Convention overthrew Robespierre and began to take the machine "
                 "apart.",
                 OURS),
            text("Source 2",
                 "War explains the date of the Terror. It does not explain the language. From the summer of 1789 deputies had "
                 "spoken of the nation as if it had one will, and they had no word for an opponent except \"enemy.\" If the "
                 "people are one, whoever votes against them must be a traitor. That is why the killing did not slow as the "
                 "danger passed. About half of those condemned to death in Paris were condemned in June and July of 1794, when "
                 "the Vendée had been beaten and French troops were marching into Belgium.",
                 OURS),
        ]),
        "questions": [
            ("eu_revolution", "source_analysis",
             "On which question do the two authors disagree?",
             "Whether the Terror came from an emergency or from the Revolution's own ideas",
             [("Whether the threat from foreign armies was real or was invented by the Convention",
               "Both accept the war. Source 2 says that it explains when the Terror happened."),
              ("Whether Robespierre alone or the whole Convention should be blamed for it",
               "Neither puts it on one man. Source 1 has the Convention overthrow him, and Source 2 does not name him."),
              ("Whether the Terror was worse in Paris or in the provinces",
               "Source 2 gives a figure for Paris, but neither author compares the two.")],
             "Source 1 says that fear and danger made the Terror and that it ended when they did. Source 2 finds its root in a "
             "way of speaking about \"the people\" that was there from the start."),
            ("eu_revolution", "source_analysis",
             "Which fact would best support the argument of Source 1?",
             "The harshest repression came in the west and at Lyon, where there had been armed revolts",
             [("In 1789 deputies had sworn to speak for the whole nation and not for their own order",
               "This helps Source 2, which finds the trouble in the idea of a nation with one will."),
              ("Many who died on the scaffold in Paris had once been leaders of the Revolution",
               "It shows how far the search for enemies went. It does not tie the killing to a danger from outside."),
              ("The law of June 1794 that sped up trials was passed when the republic's armies were advancing",
               "This is trouble for Source 1. If danger caused the Terror, success should have eased it.")],
             "If the Terror was an answer to danger, it should have been worst where the danger was greatest. Rebel regions "
             "suffered most, which fits. In 1794 trials were moved from the provinces to Paris, which swells the figure in Source 2."),
            ("eu_revolution", "source_analysis",
             "Which writer of the time came closest to the argument of Source 2?",
             "Edmund Burke, who warned that rule by abstract ideas would end in force",
             [("Thomas Paine, who said that crowds had learned cruelty from the punishments of kings",
               "Paine blamed the old governments for violence. That defends the ideas of the Revolution."),
              ("Olympe de Gouges, who protested that the rights of man had left out women",
               "She wanted the ideas of 1789 carried further. She did not see them as the source of the killing."),
              ("The Abbé Sieyès, who wrote that the Third Estate was itself a complete nation",
               "His pamphlet is an example of the language that Source 2 criticizes, not a criticism of it.")],
             "Burke wrote in 1790, before the war and the Terror, and he already looked to ideas for the danger. Source 2 does "
             "the same with hindsight. Paine and Sieyès were on the other side of that argument."),
        ],
    },
    {
        "id": "fichte-addresses", "difficulty": "hard",
        "source": text(
            "What Freedom Meant",
            "Freedom meant to them [the ancient Germans] that they remained Germans, that they continued to decide their "
            "affairs independently, in conformity with their national genius, and, likewise in conformity with this spirit, "
            "that they continued to go forward in their development and transmitted this independence to their posterity; "
            "slavery meant to them all the blessings which the Romans offered them, because in that case they must be "
            "something else than Germans—they might be half Romans. ... We, the immediate heirs of their land, their language, "
            "and their thought, owe it to them that we be still Germans.",
            "Johann Gottlieb Fichte, philosopher, Addresses to the German Nation, lectures given in Berlin in the winter of "
            "1807–1808, translated by Louis H. Gray, 1914"),
        "questions": [
            ("eu_revolution", "source_analysis",
             "Why did Fichte most likely choose to speak in Berlin about ancient Germans and Romans?",
             "French troops held the city, and an old empire could stand in for the new one",
             [("Napoleon admired ancient Rome, and Fichte hoped to win a post at his court",
               "Fichte praises those who turned Rome's gifts down. That would not please an emperor."),
              ("Prussia's schools had just dropped Latin, and he wished to defend the change",
               "Latin stayed at the heart of Prussian schools. His subject is freedom, not the timetable."),
              ("Italian soldiers were fighting beside the Prussians, and he wanted their help",
               "Prussia had been beaten the year before and was not at war. He says nothing of allies.")],
             "Napoleon had crushed Prussia at Jena in 1806. Open calls to resist could be punished, but a lecture on "
             "tribes who would not be ruled from abroad was understood by everyone in the hall."),
            ("eu_nationalism", "source_analysis",
             "How does Fichte's idea of a nation differ from the one that French revolutionaries set out in 1789?",
             "It rests on inherited language and spirit more than on citizenship under shared laws",
             [("It treats the nation as the property of the ruling family, to be passed on by marriage",
               "That is the older view of a dynasty. Fichte does not mention a king."),
              ("It takes in all who live in a land, whatever language they speak",
               "This is nearer to the French idea. He speaks of heirs of a language and a way of thinking."),
              ("It is based on membership in one church, which should unite the north and the south",
               "German speakers were divided between churches, and he gives religion no part in the passage.")],
             "In France the nation was a body of citizens with equal rights and one law. Germany had no common state, so "
             "Fichte looked to what Germans had in common before any state: language, descent and thought."),
            ("eu_nationalism", "causation",
             "In the ten years after Napoleon's fall, ideas like these were taken up most eagerly by",
             "student societies that called for a free and united Germany",
             [("the rulers who set up the German Confederation at Vienna",
               "They kept thirty-nine separate states and wanted no single nation."),
              ("Metternich, who had writers and universities placed under watch",
               "The Carlsbad Decrees of 1819 were aimed against such ideas."),
              ("Prussian officials who planned to join states together by abolishing tolls",
               "Lower tolls did bring German states closer, but the officials' aims were trade and revenue.")],
             "The first of these societies was founded at Jena in 1815, by students who had fought against Napoleon. The "
             "princes' settlement at Vienna had disappointed them, and governments soon tried to silence them."),
        ],
    },
    # ------------------------------------------------------------------ Unit 6
    {
        "id": "tocqueville-june-days", "difficulty": "hard",
        "source": text(
            "A New Kind of Rising",
            "What distinguished it also, among all the events of this kind which have succeeded one another in France for sixty "
            "years, is that it did not aim at changing the form of government, but at altering the order of society. It was not, "
            "strictly speaking, a political struggle, in the sense which until then we had given to the word, but a combat of "
            "class against class, a sort of Servile War. ... These poor people had been told that the wealth of the rich was in "
            "some way the produce of a theft practised upon themselves.",
            "Alexis de Tocqueville, a nobleman and a deputy in 1848, on the workers' rising of June 1848 in Paris, in his "
            "Recollections, translated by Alexander Teixeira de Mattos, 1896. The Servile Wars were slave revolts in ancient "
            "Rome."),
        "questions": [
            ("eu_industry", "causation",
             "Which event set off the rising?",
             "The republic moved to close the workshops that gave jobs to the unemployed",
             [("The king's ministers banned a banquet at which reformers were going to speak",
               "This set off the revolution of February, which had already brought the monarchy down."),
              ("The Assembly voted to send an army to help the tsar put down the Hungarians",
               "It was Russia that crushed the Hungarians, in 1849, and France took no part."),
              ("Louis-Napoleon Bonaparte seized power and sent the deputies home",
               "His coup came in December 1851. In June 1848 the elected Assembly was in charge.")],
             "The National Workshops had been set up after February. Conservatives in the Assembly thought them costly and "
             "dangerous, but for tens of thousands of workers they were the only thing between them and hunger."),
            ("eu_industry", "source_analysis",
             "In the last sentence Tocqueville has in mind the teaching of writers such as",
             "Pierre-Joseph Proudhon, who had attacked private property itself",
             [("Thomas Malthus, who had held that the numbers of the poor would outrun their food",
               "Malthus blamed the growth of population and not the rich."),
              ("François Guizot, the minister who had praised those who grew rich by work and saving",
               "Guizot defended the propertied. His government had just been overthrown."),
              ("Joseph de Maistre, who had taught that order rests on the throne and the church",
               "De Maistre was a conservative who had no sympathy with attacks on property.")],
             "Proudhon had written in 1840 that property is theft, and other socialists argued that workers were robbed of what "
             "they made. Tocqueville, a landowner, "
             "thought this a false idea that had misled \"poor people,\" and his words show it."),
            ("eu_nationalism", "causation",
             "How did the June Days most affect French politics over the next few years?",
             "They frightened owners of property, large and small, into backing a strong ruler",
             [("They persuaded the Assembly to give workers a share in running the factories",
               "The Assembly turned against such plans. The workshops stayed closed."),
              ("They brought the Bourbon kings back to the throne that they had lost in 1830",
               "The Bourbons never returned. The republic had won the battle in Paris, and it lasted until 1852."),
              ("They led France into a war with Austria to turn attention away from trouble at home",
               "France stayed out of war in these years. It fought Austria only in 1859.")],
             "In December 1848 millions of voters, most of them peasants, made Louis-Napoleon Bonaparte president. He "
             "promised order, and within four years he had made himself Emperor Napoleon III."),
        ],
    },
    {
        "id": "factory-two-views", "difficulty": "easy",
        "source": several("Machines and Mill Hands", [
            text("Source 1",
                 "One great advantage which we may derive from machinery is from the check which it affords against the "
                 "inattention, the idleness, or the dishonesty of human agents. ... [T]he improvements which are often made in "
                 "machinery in consequence of 'a strike' amongst the workmen, most frequently do injury, of greater or less "
                 "duration, to that particular class which gave rise to them.",
                 "Charles Babbage, British mathematician and inventor, On the Economy of Machinery and Manufactures, 1832"),
            text("Source 2",
                 "[W]hen children of seven years of age, or, by probability, younger, [had] to work fourteen hours every day in "
                 "the week, Sundays excepted, any addition was severely felt, and they had to stop at the mill during dinner "
                 "time, to clean the frames every other day. Once in ten days, or a fortnight, the whole of the finer machinery "
                 "used to be taken to pieces and cleaned, and then they had to remain at the mill from morning till night ... .",
                 "John Brown, a journalist, A Memoir of Robert Blincoe, 1828, from talks with a man who had been sent to a "
                 "cotton mill as an orphan about 1799. A radical publisher, Richard Carlile, printed it."),
        ]),
        "questions": [
            ("eu_industry", "source_analysis",
             "Which statement best describes a difference between the two sources?",
             "Source 1 sees the machine as a way to control workers, and Source 2 shows it ruling their lives",
             [("Source 1 predicts that machines will make strikes succeed, and Source 2 calls on workers to strike",
               "Source 1 says that strikes hurt the strikers, since owners answer with new machines."),
              ("Source 1 wants machines to take the place of children, and Source 2 wants children to learn to mend them",
               "Source 1 does not mention children, and Source 2 describes the cleaning as a burden, not as training."),
              ("Source 1 says that machines have made workers rich, and Source 2 says that they have left them idle",
               "Source 1 does not speak of wages. Source 2 shows too much work and not too little.")],
             "Babbage looks at the factory from the office, where the worker's \"idleness\" is a cost. Blincoe's memoir looks "
             "from the floor, where cleaning the machine took the children's dinner hour."),
            ("eu_industry", "source_analysis",
             "Why should a historian check the details in Source 2 against other evidence before relying on them?",
             "It was written and printed by people who were campaigning against the factory owners",
             [("It was written by a mill owner who wanted to make his rivals look bad",
               "Its author was a journalist, and its publisher a radical, not an owner."),
              ("It was written so long afterward that no one who had worked in such mills was still alive",
               "Blincoe himself was alive and told the story. Others from the same mills were alive too."),
              ("It was meant as a novel, and its hero had never lived",
               "Blincoe was a real person, and the book presents his life as fact.")],
             "The book was used in the campaign for laws on factory hours. That does not make it false, but such writers chose "
             "the worst cases. Reports by inspectors and doctors can show how common they were."),
            ("eu_industry", "causation",
             "Books like the one in Source 2 helped to bring about which measure?",
             "An act of 1833 that limited children's hours in textile mills and sent out inspectors",
             [("An act of 1834 that gave poor families weekly payments so that children need not work",
               "The Poor Law of that year did the opposite and cut help outside the workhouse."),
              ("A law of 1846 that repealed the tariffs on imported grain",
               "The Corn Laws were repealed after a campaign led by manufacturers who wanted cheaper bread."),
              ("A law of 1799 that made it a crime for workers to join together for higher wages",
               "This came earlier, and it was aimed against workers.")],
             "In 1832 a committee of Parliament heard people who had worked in mills as children. The next year's act barred children under nine from most "
             "textile mills, limited the hours of older ones and, for the first time, sent inspectors to enforce the rules."),
        ],
    },
    {
        "id": "chadwick-ages", "difficulty": "easy",
        "source": table(
            "Average age at death, in years, in three places in England. Rutland was a farming county; Manchester and Liverpool "
            "were fast-growing cities. Gentry includes the professions; trade includes farmers. Source: Edwin Chadwick, Report on the Sanitary Condition of the Labouring Population of "
            "Great Britain, 1842.",
            ["Place", "Gentry", "Trade", "Laborers"],
            [["Rutland", 52, 41, 38], ["Manchester", 38, 20, 17], ["Liverpool", 35, 22, 15]]),
        "questions": [
            ("eu_industry", "causation",
             "Wages in Manchester were almost twice as high as in Rutland. Which conclusion did Chadwick draw from figures like "
             "these?",
             "Filth, bad drains and crowding shortened lives whatever people earned",
             [("Work at the machines was the main reason why children died young in the cities",
               "He argued that children who stayed at home in such towns were no healthier than those in the factories."),
              ("Germs in the water had spread cholera from house to house",
               "Hardly anyone knew of germs in 1842. Chadwick blamed the foul air that rose from dirt."),
              ("Families would live longer if they were sent back to the farms they had left",
               "His remedy was to mend the towns with drains, water and street cleaning.")],
             "The average was 38 for a laborer's family in Rutland and 38 for a gentleman's family in Manchester. Chadwick concluded "
             "that the place was killing people, and that a place can be cleaned."),
            ("eu_industry", "source_analysis",
             "Why would it be wrong to conclude that most laborers in Liverpool died at about the age of 15?",
             "So many died as small children that the average falls far below the age that others reached",
             [("The averages were worked out for all classes together",
               "The table gives each class a column of its own."),
              ("The figures leave out everyone who died before the age of five",
               "They are included, and that is what makes the averages so low."),
              ("Few of the city's laborers were ill, since most had only just arrived from the country",
               "Newcomers lived in the most crowded streets and suffered badly from disease.")],
             "Chadwick's report says that 62 of every 100 deaths among Liverpool's working people were of children under "
             "five. Those who lived through childhood often reached forty, fifty or more."),
            ("eu_industry", "causation",
             "The report helped to bring about which response by the British state?",
             "A law of 1848 that let towns set up boards to provide drains and clean water",
             [("A law of 1832 that gave seats in Parliament to the new industrial cities",
               "That reform came ten years before the report and dealt with elections."),
              ("A law of 1834 that made poor people enter a workhouse to get help",
               "Chadwick had worked on that law too, but it came before the report."),
              ("A law of 1911 that insured workers against sickness and unemployment",
               "That was the work of a later generation, whose idea of the state went much further.")],
             "Cholera was spreading across Europe again when Parliament passed the Public Health Act of 1848. It was a first step "
             "from leaving towns alone toward the state's care for health."),
        ],
    },
    {
        "id": "pankhurst-windows", "difficulty": "medium",
        "source": text(
            "Broken Windows",
            "The smashing of windows is a time-honoured method of showing displeasure in a political situation. ... In "
            "Winchester a few years ago, to give but one instance, a great riot took place as a protest against the removal of a "
            "historic gun from one part of the town to another. In the course of this riot windows were broken and other "
            "property of various kinds was destroyed, very serious damage being done. No punishment was administered in respect "
            "of this riot ... . Window-breaking, when Englishmen do it, is regarded as honest expression of political opinion. "
            "Window-breaking, when Englishwomen do it, is treated as a crime.",
            "Emmeline Pankhurst, founder of the Women's Social and Political Union, My Own Story, 1914"),
        "questions": [
            ("eu_industry", "source_analysis",
             "The story of the Winchester riot was most useful to Pankhurst as an answer to people who said that",
             "women who broke the law had shown themselves unfit to be voters",
             [("women already had enough influence through their husbands' votes",
               "This was a common argument, but the riot story does not touch it."),
              ("working women needed higher wages more than they needed the vote",
               "The passage is about how the law treats protest. It says nothing of wages."),
              ("the police had been too harsh with the men who rioted at Winchester",
               "Her complaint is that those men were not punished at all.")],
             "Nobody proposed to take the vote from the men of Winchester. If a riot over a gun did not make them unfit, she "
             "implies, a few broken windows could not be the real reason for refusing women."),
            ("eu_industry", "causation",
             "Which fact best explains why Pankhurst's group turned to acts like these after 1905?",
             "Forty years of petitions and bills had not won women the vote for Parliament",
             [("Parliament had taken from women the right to vote for town councils",
               "Many women who paid local taxes did have that vote, and they kept it."),
              ("The Labour Party had offered women the vote in return for a campaign of damage",
               "No party made such an offer. Leading politicians condemned the damage."),
              ("The government had made it illegal to belong to a society for women's suffrage",
               "Such societies were legal. The largest of them kept to peaceful methods.")],
             "Women had petitioned Parliament since the 1860s, and bill after bill had failed. Pankhurst concluded that ministers "
             "would act only when it cost them something not to."),
            ("eu_industry", "source_analysis",
             "Millicent Fawcett led a much larger suffrage society that kept within the law. Her main objection to acts like these "
             "was that they",
             "turned the public and members of Parliament against the cause",
             [("asked for the vote too soon, before girls had proper schooling",
               "Fawcett had been asking for the vote since the 1860s and wanted it at once."),
              ("drew attention away from the need to keep women out of men's trades",
               "She supported wider work for women. She had no wish to shut them out."),
              ("copied the methods of trade unions, which she held to be illegal",
               "Unions were legal, and her quarrel was with damage to property.")],
             "Both wanted the same law and disagreed about how to get it. Historians still argue about which helped more, and about "
             "how far women's work in the First World War changed minds before the act of 1918."),
        ],
    },
    # ------------------------------------------------------------------ Unit 7
    {
        "id": "millet-gleaners", "difficulty": "medium",
        "source": image(
            "apeuro-gleaners", "Three Women in a Field",
            "A painting of three women in a wide field that has been harvested. Two bend down to the ground to pick up single "
            "stalks of grain, and the third, half bent, holds a small bundle. They wear rough, heavy clothes, and scarves "
            "cover their heads and hide most of their faces. They fill the front of the picture and are in shadow. Far behind "
            "them, in bright light, a crowd of workers loads a wagon beside tall stacks of grain, and a man on a horse "
            "watches.",
            "Jean-François Millet, The Gleaners, shown in Paris in 1857. Gleaners were poor villagers who were allowed to "
            "gather what the harvesters had left."),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "The painting is best described as an example of",
             "Realism, which treated the daily life of ordinary people as a serious subject",
             [("Romanticism, which set lonely figures against storms and mountains",
               "The field is flat and calm, and the women are absorbed in dull work."),
              ("Impressionism, which caught passing light with quick strokes of bright color",
               "That style appeared in the 1870s. These figures are solid and the colors are dark."),
              ("Neoclassicism, which took its stories and its poses from Greece and Rome",
               "No ancient story is told here. The subject is a job that any villager would have known.")],
             "After 1848 many artists and writers turned to the world as it was. Millet, who came from a farming family, gave "
             "three of the poorest people in a village the size and weight once kept for saints and generals."),
            ("eu_nationalism", "causation",
             "Many well-off viewers disliked the painting in 1857. Which event most likely explains their unease?",
             "The rising of workers in 1848, which had made the poor seem a threat to property",
             [("The rule of the Paris Commune, when radicals governed the capital",
               "The Commune came in 1871, fourteen years after the picture was shown."),
              ("The defeat of France by Prussia, for which peasant soldiers were blamed",
               "The war with Prussia began in 1870."),
              ("The coup of Napoleon III in 1851, which had handed power to the villages",
               "Most peasants voted for him, but power went to him and his ministers. He promised to protect property.")],
             "Critics saw more than a farm scene. With 1848 fresh in mind, and with socialists speaking for the poor, three large "
             "figures bent over scraps behind a rich harvest looked to some like an accusation."),
            ("eu_industry", "source_analysis",
             "The painting would be most useful as evidence for which statement about France in the 1850s?",
             "Farm work and old village customs still shaped many people's lives",
             [("Steam-powered machines had taken over most of the work of the harvest",
               "The harvest in the background is being done by hand. Farm machines were still rare in France."),
              ("Serfs still owed their lords several days of unpaid labor each week",
               "The last serfs in France were freed in 1789. Gleaning was a right of the poor, not a duty."),
              ("Most families had left the land for factory towns in the north",
               "Most French people still lived in villages. The towns grew more slowly than Britain's.")],
             "France industrialized more gradually than Britain, and well into the century most of its people lived in the "
             "country. The right to glean was centuries old and lasted beside railroads and factories."),
        ],
    },
    {
        "id": "zola-dreyfus", "difficulty": "medium",
        "source": text(
            "It Is a Crime",
            "It is a crime to mislead opinion, to utilize for a task of death this opinion that they have perverted to the point "
            "of delirium. It is a crime to poison the minds of the little and the humble, to exasperate the passions of reaction "
            "and intolerance, while seeking shelter behind odious anti-Semitism, of which the great liberal France of the rights "
            "of man will die, if she is not cured. It is a crime to exploit patriotism for works of hatred, and, finally, it is a "
            "crime to make the sword the modern god, when all human science is at work on the coming temple of truth and justice.",
            "Émile Zola, novelist, open letter to the president of France, printed on the front page of a Paris newspaper, "
            "January 13, 1898, in an English translation of the same year"),
        "questions": [
            ("eu_nationalism", "causation",
             "What had just happened to provoke this letter?",
             "An army court had cleared an officer of the treason for which an innocent Jewish captain was in prison",
             [("The government had taken French citizenship away from the Jews of Paris",
               "French Jews had been citizens since 1791, and the republic did not take that away."),
              ("The Church had been cut off from the state and had blamed Jewish politicians for the loss",
               "Church and state were separated in 1905, partly as a result of this affair."),
              ("A Jewish captain had been found to have sold secrets to Germany and had confessed",
               "This was the false charge. Alfred Dreyfus was innocent and never confessed.")],
             "Dreyfus had been sentenced in 1894. When evidence pointed to another officer, the army tried that man and "
             "acquitted him behind closed doors. Zola accused the generals by name, so that he would be put on trial himself."),
            ("eu_nationalism", "source_analysis",
             "By speaking of \"the great liberal France of the rights of man,\" Zola appeals most directly to",
             "the ideals of 1789, which the Third Republic claimed as its own",
             [("the glory that French armies had won under Napoleon",
               "He warns against making \"the sword the modern god.\" Army glory is what his opponents invoked."),
              ("the charity that the Catholic faith asks of all Christians",
               "He puts his hope in \"human science\" and does not appeal to the Church."),
              ("the claim of socialists that workers of all nations share one cause",
               "He speaks of France and of rights that belong to every person, not of one class.")],
             "The Declaration of the Rights of Man promised equality before the law. Zola makes the case a test of whether the "
             "republic meant it. The affair split the country for years over that question."),
            ("eu_nationalism", "causation",
             "Theodor Herzl, a Vienna newspaper's reporter in Paris, wrote about the first trial. Which conclusion did he set out "
             "in a book of 1896?",
             "Jews would be secure only in a state of their own",
             [("Jews would be accepted if they gave up the customs that set them apart",
               "Many Jews in western Europe had hoped so. Herzl had come to think that it would never be enough."),
              ("Jews should put their hopes in the workers' parties, which would end all prejudice",
               "Some Jews in Russia and elsewhere did so. Herzl looked to a nation and not to a class."),
              ("Jews should leave the cities of Europe for farms in the United States",
               "Millions did leave eastern Europe for America, mostly for its cities. This was not Herzl's plan.")],
             "If such crowds could shout against Jews in the country that had first made them citizens, Herzl doubted that they "
             "were safe anywhere. Zionism, the movement he led, answered the nationalism of others with one for Jews."),
        ],
    },
    {
        "id": "congo-report", "difficulty": "hard",
        "source": several("Who Emptied the Villages?", [
            text("Source 1",
                 "Communities I had formerly known as large and flourishing centres of population are to-day entirely gone, or now "
                 "exist in such diminished numbers as to be no longer recognizable. ... The population of the lake-side towns would "
                 "seem to have diminished within the last ten years by 60 or 70 per cent. It was in 1893 that the effort to levy an "
                 "india-rubber imposition [a tax paid in rubber] in this district was begun, and for some four or five years this "
                 "imposition could only be collected at the cost of continual fighting.",
                 "Roger Casement, British consul, report on a journey in the Congo Free State, printed for the British "
                 "Parliament, 1904. The Free State was the private possession of King Leopold II of Belgium."),
            text("Source 2",
                 "It is, no doubt, unfortunately only too true that the population has diminished; but the diminution is due to "
                 "other causes than to the exercise on the native population of a too exacting or oppressive Administration. It is "
                 "owing chiefly to the sleeping-sickness, which is decimating the population throughout Equatorial Africa.",
                 "Government of the Congo Free State, reply to Casement's report, 1904, translated from the French"),
        ]),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "Which finding would most strengthen Source 1 against the answer given in Source 2?",
             "Nearby districts with sleeping sickness but no rubber tax had kept most of their people",
             [("Sleeping sickness was killing great numbers of people in British Uganda in the same years",
               "It was, and this helps Source 2. It shows what the disease could do without any rubber tax."),
              ("The Free State's own doctors had been slow to study the sickness and to open hospitals",
               "This is a fault of the government, but it would still leave the sickness as the cause."),
              ("Exports of rubber from the Free State had risen many times over since 1893",
               "They had. That shows how hard rubber was sought, not what became of the villagers.")],
             "The two agree that the villages had emptied and differ about the cause. To test them, look for places where only "
             "one of the two causes was at work. Casement's own report calls sleeping sickness probably one of "
             "the chief causes, beside forced labor and violence."),
            ("eu_nationalism", "source_analysis",
             "Which question should a historian ask first about the reliability of Source 2?",
             "What did its authors stand to lose if other governments believed Casement?",
             [("Did its authors wish to win the Congo for the British Empire?",
               "They were defending the rule of King Leopold against a report by a British official."),
              ("Did its authors write so long after the events that they had forgotten them?",
               "It was written in March 1904, about a month after the report was printed."),
              ("Did its authors know that Africans in the region had died of any illness?",
               "They did, and they build their case on it. The doubt is about what they leave out.")],
             "The authors spoke for the king whose profits and whose right to rule were under attack. That does not prove them "
             "wrong, but their account needs checking against witnesses with less at stake."),
            ("eu_nationalism", "causation",
             "What was the most important result of the campaign to which Source 1 belonged?",
             "Belgium's parliament took the colony out of the king's hands in 1908",
             [("Britain and France divided the colony between them in 1908",
               "They kept to their own colonies. Rivalry was one reason why neither could have it."),
              ("The Congo became independent under the care of the great powers",
               "Independence came only in 1960."),
              ("The powers met at Berlin in 1884 and laid down rules for claiming land in Africa",
               "That meeting came twenty years earlier. It was where Leopold won recognition for his claim.")],
             "Reports, photographs and public meetings in Britain, America and Belgium itself made Leopold's rule a scandal. The "
             "Belgian state took over. The worst abuses lessened, but the Congo remained a colony."),
        ],
    },
    # ------------------------------------------------------------------ Unit 8
    {
        "id": "alliances-1914", "difficulty": "easy",
        "source": figure(M.europe_1914(**M.ALLIANCES_1914)),
        "questions": [
            ("eu_nationalism", "causation",
             "Which aim of Bismarck's foreign policy after 1871 had failed by the time shown on the map?",
             "Keeping France without allies",
             [("Joining Austria's Germans to the German Empire",
               "Bismarck had fought to keep Austria out of Germany. He did not try to add its Germans."),
              ("Building a navy as large as Britain's",
               "That was the ambition of William II, after he had dismissed Bismarck in 1890."),
              ("Winning back Alsace and Lorraine",
               "Germany had taken these lands in 1871. It was France that wanted them back.")],
             "Bismarck knew that France would want revenge for 1871 and used treaties to keep it alone. After he fell, Russia's "
             "treaty with Germany lapsed, and by 1894 France and Russia were allies."),
            ("eu_wwi", "causation",
             "In July 1914 Austria-Hungary attacked Serbia. How did the ties shown on the map help to turn this into a general "
             "war?",
             "Russia backed Serbia, and each power's partners were then drawn in",
             [("Serbia belonged to the Entente, whose members had promised to defend it",
               "Serbia is unshaded on the map. Russia supported it without a treaty of alliance."),
              ("The Ottoman Empire controlled Serbia and called on Germany for help",
               "Serbia had long been independent, and the Ottomans joined the war only in the autumn."),
              ("Italy entered the war at once on the side of Germany, as its treaty required",
               "Italy stayed out in 1914, saying that its allies were the attackers. It joined the other side in 1915.")],
             "Russia mobilized to support Serbia, Germany declared war on Russia and France, and the attack through Belgium "
             "brought in Britain. In about a week a Balkan quarrel had become a European war."),
            ("eu_wwi", "source_analysis",
             "Germany's generals had made their war plans with the position of its neighbors in mind. What did they plan to do "
             "first?",
             "Strike at France with most of the army before Russia was ready",
             [("Hold the line in the west and march on St. Petersburg",
               "The plan was the reverse. A small force was to hold the east while the west was decided."),
              ("Land an army in Britain before its navy could gather",
               "Germany had no plan to invade Britain. Its fleet was too weak for that."),
              ("Send troops through the Balkans to seize the Suez Canal",
               "Suez lay far from the main fronts. The first blow was aimed at Paris, through Belgium.")],
             "With France on one side and Russia on the other, Germany faced war on two fronts. Russia was large and slow to "
             "gather its army, so speed in the west seemed the way out. The plan failed at the Marne in September 1914."),
        ],
    },
    {
        "id": "red-wedge", "difficulty": "easy",
        "source": image(
            "apeuro-red-wedge", "A Poster in Shapes",
            "A poster made of flat shapes in red, black, white and gray. The left part of the background is white and the right "
            "part is black. A large red triangle comes from the left, and its sharp point cuts into a big white circle that lies "
            "on the black. Small red, gray and white splinters are scattered around the point. Four large Russian words are "
            "spread over the picture: KLINOM and KRASNYM beside the triangle, BEI on the circle and BELYKH on the black.",
            "El Lissitzky, poster made in Russia, 1919–1920. The words mean \"Beat the Whites with the Red Wedge.\""),
        "questions": [
            ("eu_wwi", "source_analysis",
             "The poster was made for which struggle?",
             "The civil war between the Bolsheviks and the armies that opposed them",
             [("The war between Russia and Japan for control of Korea and Manchuria",
               "That war was fought in 1904 and 1905, under the tsar."),
              ("The hunt for enemies inside the Communist Party under Stalin",
               "The great purges came in the 1930s. The Whites were armed opponents of the revolution."),
              ("The attack on Finland by the Soviet Union in the winter of 1939",
               "The poster is twenty years older. \"Whites\" here means the anti-Bolshevik side in Russia.")],
             "The Reds were the Bolsheviks. The Whites were an uneasy mix of monarchists, liberals and officers, helped by "
             "foreign powers. The civil war lasted from 1917 or 1918 until the Reds had won, about 1921."),
            ("eu_wwi", "source_analysis",
             "Why did a large picture with only four words suit the makers of this poster?",
             "Many of the soldiers and workers whom it had to reach could hardly read",
             [("The academies of art, whose approval was needed, taught painters to work in this way",
               "The academies taught drawing from life. This style was a revolt against them."),
              ("The message had to be hidden from spies on the other side",
               "It was meant to be seen and understood at a glance. The words say what the shapes mean."),
              ("Western buyers of modern art were expected to pay for the printing",
               "It was printed for the Red Army's political department, not for buyers abroad.")],
             "The census of 1897 found that only 28 percent of the empire's people could read, and twenty years later many "
             "still could not. A red point splitting a white circle needs no "
             "schooling. To artists like Lissitzky, new shapes also seemed right for a new society."),
            ("eu_wwii", "causation",
             "By the late 1930s art of this kind had vanished from Soviet posters. Why?",
             "The state now demanded lifelike pictures of heroic workers and leaders",
             [("Peace had closed the offices that ordered posters and paid the artists",
               "The state went on printing posters in great numbers through the 1930s and after."),
              ("Italian fascists had taken the style over and made it their own",
               "Some modern artists did work for Mussolini, but that is not why Soviet policy changed."),
              ("Soviet artists were free to follow public taste, and it had turned to landscapes",
               "They were not free. Work had to pass the party and the official unions of artists.")],
             "From the early 1930s Socialist Realism was the only approved style. Stalin's officials called abstract art empty "
             "and wanted pictures that glorified the plan, the farm and the leader."),
        ],
    },
    {
        "id": "keynes-treaty", "difficulty": "medium",
        "source": text(
            "What the Treaty Left Out",
            "The Treaty includes no provisions for the economic rehabilitation of Europe,—nothing to make the defeated Central "
            "Empires into good neighbors, nothing to stabilize the new States of Europe, nothing to reclaim Russia; nor does it "
            "promote in any way a compact of economic solidarity amongst the Allies themselves ... . The Council of Four paid no "
            "attention to these issues, being preoccupied with others,—Clemenceau to crush the economic life of his enemy, Lloyd "
            "George to do a deal and bring home something which would pass muster for a week, the President to do nothing that was "
            "not just and right.",
            "John Maynard Keynes, economist, The Economic Consequences of the Peace, London, December 1919. Keynes had been at the "
            "Paris conference for the British Treasury and had resigned in June."),
        "questions": [
            ("eu_wwi", "source_analysis",
             "How should what the credit line says about Keynes affect the way a historian uses this passage?",
             "He knew the talks from inside, but he was still arguing a case that he had lost there",
             [("He left before the talks opened, so he can only be repeating what others had told him",
               "He was in Paris from January to June 1919 and took part in the work on reparations."),
              ("He had signed the treaty for Britain, so he would try to hide its faults",
               "He did not sign it, and the passage is an attack on it."),
              ("He was an economist, so his remarks about the leaders can be left out of account",
               "He sat in meetings with these men. The judgments are sharp, but they come from a witness.")],
             "An insider's account is valuable, and one written in anger months after a defeat is not neutral. The neat, mocking "
             "portraits of the three leaders are part of his argument."),
            ("eu_wwi", "source_analysis",
             "A defender of Clemenceau would most likely answer by pointing out that",
             "northern France lay in ruins and the French feared another invasion",
             [("France had made peace without asking Germany for money or land",
               "France demanded both, and it got Alsace-Lorraine back and a share of reparations."),
              ("the United States had promised to cancel the war debts of its allies",
               "It refused to do so, which made France all the more anxious to be paid by Germany."),
              ("Germany's factories had been destroyed, so it could never be a danger again",
               "The war was fought mostly outside Germany. Its industry was whole, and that was what worried the French.")],
             "Germany had invaded France twice in fifty years, and in 1914–1918 much of the fighting was on French soil. To "
             "Clemenceau, limits on German strength were a matter of safety and not of spite."),
            ("eu_wwii", "causation",
             "How did arguments like this one most affect British policy in the 1930s?",
             "They helped to make giving way to Germany look like simple fairness",
             [("They led Britain to send troops into the Ruhr to collect what Germany owed",
               "French and Belgian troops occupied the Ruhr in 1923. Britain took no part."),
              ("They persuaded Britain to raise the sum that Germany had to pay",
               "Reparations were cut in 1924 and 1929 and ended in 1932."),
              ("They convinced Parliament to leave the League of Nations in protest",
               "Britain remained a member. It was Germany that walked out, in 1933.")],
             "The book sold widely and was believed. When Hitler broke the treaty's terms, many in Britain thought that he was "
             "only undoing an injustice, and that made appeasement easier to defend."),
        ],
    },
    {
        "id": "pact-and-protocol", "difficulty": "hard",
        "source": several("Two Papers Signed in One Night", [
            text("Source 1",
                 "[The parties agree] to desist from any act of violence, any aggressive action, and "
                 "any attack on each other, either individually or jointly with other powers. ... Should one of the High "
                 "Contracting Parties become the object of belligerent action by a third power, the other High Contracting Party "
                 "shall in no manner lend its support to this third power.",
                 "Treaty between Germany and the Soviet Union, Moscow, August 23, 1939, translated by the U.S. Department of "
                 "State, 1948"),
            text("Source 2",
                 "In the event of a territorial and political rearrangement in the areas belonging to the Baltic States (Finland, "
                 "Estonia, Latvia, Lithuania), the northern boundary of Lithuania shall represent the boundary of the spheres of "
                 "influence of Germany and the U.S.S.R. ... In the event of a territorial and political rearrangement of the areas "
                 "belonging to the Polish state the spheres of influence of Germany and the U.S.S.R. shall be bounded approximately "
                 "by the line of the rivers Narew, Vistula, and San. ... This protocol shall be treated by both parties as strictly "
                 "secret.",
                 "Protocol signed with the treaty, from the same collection"),
        ]),
        "questions": [
            ("eu_wwii", "source_analysis",
             "What does Source 2 show that a reader of Source 1 alone in August 1939 could not have known?",
             "The treaty was also an agreement to divide the lands between the two states",
             [("The two states had promised to fight side by side against Britain and France",
               "Neither paper says so. The Soviet Union stayed out of the war in the west."),
              ("The two states expected to go to war with each other within ten years",
               "Many people guessed at this, but nothing in the protocol says it."),
              ("Germany had offered to guarantee Poland's borders if the Poles gave up Danzig",
               "The protocol guarantees nothing to Poland. It draws a line through the middle of the country.")],
             "Source 1 looks like a promise to keep the peace. Source 2 draws a line through Poland and gives the Baltic states "
             "to one side or the other. \"Rearrangement\" was a quiet word for invasion."),
            ("eu_wwii", "causation",
             "Which consideration best explains why Stalin agreed to these papers?",
             "He doubted that Britain and France would fight beside him and wanted time and land",
             [("He hoped that Hitler would give up anti-communism in return for Soviet grain",
               "Stalin was not so trusting. Trade was part of the bargain, but he wanted safety and territory."),
              ("He had been beaten by Germany in a short war and had to accept its terms",
               "The two had not fought. Germany attacked the Soviet Union only in June 1941."),
              ("He needed German help against a Polish army that had crossed his border",
               "Poland had not attacked. It was Soviet troops who crossed the border, on September 17, 1939.")],
             "Britain and France had left the Soviet Union out at Munich in 1938, and talks with them in 1939 went slowly. Hitler "
             "offered at once what they could not: half of Poland and a free hand in the Baltic."),
            ("eu_coldwar", "causation",
             "The Soviet government denied that Source 2 existed until 1989. Why did its admission in that year matter so much?",
             "It strengthened the claim of Estonians, Latvians and Lithuanians that they had been annexed by force",
             [("It proved to the world that the Soviet Union had started the war in 1939",
               "Germany invaded first. The protocol shows a share in the guilt, and it does not move the start of the war."),
              ("It forced Poland to hand back the lands in the west that it had taken from Germany",
               "Poland kept that border, and a united Germany confirmed it by treaty in 1990."),
              ("It gave East Germany a reason to leave the alliance with Moscow",
               "East Germany's crisis came from its own people. The protocol was not the issue there.")],
             "On August 23, 1989, fifty years after the signing, about two million people joined hands across the three Baltic "
             "republics. If their union with Moscow rested on a secret bargain with Hitler, it had no right to last."),
        ],
    },
    # ------------------------------------------------------------------ Unit 9
    {
        "id": "wall-1961", "difficulty": "easy",
        "source": image(
            "apeuro-wall-1961", "Building Work in Berlin",
            "A black-and-white photograph taken from above in cold, misty weather. A high, smooth wall curves across the picture. "
            "Behind it about fifteen men in dark coats and caps work on a second, wide row of concrete slabs, with three cranes "
            "and two trucks. The space in front of the wall is empty except for posts, a line of barbed wire and a road sign, and "
            "a row of bare trees stands in the distance.",
            "East German workers strengthening the Berlin Wall, November 20, 1961. United States government photograph."),
        "questions": [
            ("eu_coldwar", "causation",
             "Which problem had led the East German government to close the border in Berlin three months before this picture was "
             "taken?",
             "Many of its citizens, often young and skilled, were leaving through Berlin",
             [("Workers from West Berlin were taking the best-paid jobs in the eastern half of the city",
               "The pull was the other way. Tens of thousands of easterners had jobs in West Berlin."),
              ("Soviet troops were being called home, so that the city could no longer be guarded",
               "Soviet troops stayed in East Germany until 1994. They stood behind the East German police that August."),
              ("The Western powers had cut off food and fuel to the Soviet sector",
               "It was Stalin who had cut off West Berlin, in 1948, and the West answered with an airlift.")],
             "About 3.5 million people, some 20 percent of the population, had left East Germany by 1961. Elsewhere the border "
             "was fenced, but in Berlin one could take a train across, until August 13. By November the first wall was being made "
             "thicker."),
            ("eu_coldwar", "source_analysis",
             "American, British and French troops stood in West Berlin and did not stop the work. Why not?",
             "Their own sectors were left alone, and nobody wished to risk a nuclear war",
             [("They had agreed in 1945 that the Soviet Union might close the city if it wished",
               "The agreements of 1945 set up four sectors with movement between them. The West protested."),
              ("They welcomed the wall, since West Germany could not find work for the newcomers",
               "West Germany was short of workers. It began to recruit in Turkey that very autumn."),
              ("Their governments heard of the closing of the border only after several weeks",
               "The news went round the world on the same day, August 13. The West protested and moved no troops.")],
             "The wall was cruel to Berliners, but it did not touch the West's rights in the city. President Kennedy judged that a "
             "wall was better than a war. Both sides came to live with a divided Europe."),
            ("eu_coldwar", "causation",
             "Which event of 1989 first made it possible for East Germans to get around the wall?",
             "Hungary opened its border with Austria",
             [("Poland's Solidarity movement won the elections of June",
               "This showed that communist rule could be voted out, but it opened no road to the West."),
              ("West Germany left NATO and became a neutral state",
               "It did not. A united Germany stayed in NATO in 1990."),
              ("Soviet troops in Leipzig took the side of the marchers",
               "Soviet troops stayed in their barracks, and the marches there were in October.")],
             "Hungary began to take down its fence in May and let East Germans leave for Austria in September. Thousands went. "
             "The government in East Berlin had lost control of its people before the wall opened on November 9."),
        ],
    },
    {
        "id": "two-blocs-1955", "difficulty": "medium",
        "source": several("Two Alliances", [
            figure(M.europe_1955(**M.BLOCS_1955)),
            text("From the Warsaw Pact",
                 "The Contracting Parties, ... mindful ... of the situation created in Europe by the ratification of the Paris "
                 "agreements, which envisage the formation of a new military alignment ... with the participation of a remilitarized "
                 "Western Germany and the integration of the latter in the North-Atlantic bloc, which increased the danger of "
                 "another war ...; being desirous of further promoting and developing friendship, cooperation and mutual assistance "
                 "in accordance with the principles of respect for the independence and sovereignty of states and of noninterference "
                 "in their internal affairs, have decided to conclude the present Treaty.",
                 "Treaty signed by the Soviet Union and seven allies, Warsaw, May 14, 1955, English text published by the U.S. "
                 "Department of State, 1957"),
        ]),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "Which action most clearly broke the principles named at the end of the text?",
             "Soviet tanks put down a government in Hungary that wanted to leave the pact in 1956",
             [("Soviet troops left Austria in 1955 in return for its promise to stay neutral",
               "This fits the principles. Austria is unshaded on the map and became fully independent."),
              ("Soviet missiles were placed in Cuba in 1962 with the consent of its government",
               "This brought the world near to war, but the Cuban government had agreed to it."),
              ("The United States and Britain flew food into West Berlin in 1948 and 1949",
               "This came before the treaty, and it was not the work of a state that signed it.")],
             "The treaty promised respect for \"independence and sovereignty\" and no meddling in home affairs. In Hungary, and "
             "again in Czechoslovakia in 1968, Moscow used force against allied governments that went their own way."),
            ("eu_coldwar", "causation",
             "Yugoslavia had a communist government. Why is it unshaded on the map?",
             "Its leader, Tito, had broken with Stalin in 1948 and joined neither side",
             [("Allied troops still occupied it, and it was waiting for a peace treaty",
               "Tito's own army had done much to free the country by 1945. No Allied zones were set up there."),
              ("Its communists had agreed to stay neutral if Soviet troops went home",
               "That is closer to the case of Austria. The Red Army had passed through Yugoslavia in 1944 and moved on."),
              ("The other members had refused to admit a state with so many different peoples",
               "The Soviet Union itself held more peoples than Yugoslavia. That was no bar.")],
             "Tito had come to power mainly through his own Partisans and would not take orders. Stalin expelled his party from the communist "
             "movement, and Yugoslavia then accepted aid from the West while it stayed communist."),
            ("eu_wwii", "causation",
             "The change in West Germany that the text describes caused special alarm in Poland and Czechoslovakia mainly because",
             "German armies had occupied both countries only ten years before",
             [("West Germany had already sent soldiers across East Germany to their borders",
               "It had no army at all until 1955, and no such march took place."),
              ("both countries had fought on Germany's side and feared to be punished for it",
               "Germany broke up Czechoslovakia in 1939 and then overran Poland. Hungary and Romania had been its allies."),
              ("their own governments had hoped to join the North Atlantic alliance first",
               "Communist governments that looked to Moscow had no such hope.")],
             "Poland had lost nearly a fifth of its people in the war. Moscow used the memory for its own ends, but the fear of a "
             "new German army was real, and it was felt in France as well."),
        ],
    },
    {
        "id": "wives-and-wages", "difficulty": "medium",
        "source": text(
            "Wives and Wages",
            "Frenchwomen voted for the first time in 1945, and for twenty years little seemed to follow. A married woman in France "
            "needed her husband's consent to take a job or open a bank account until a law of 1965. In West Germany the civil code "
            "put a wife's housework before her right to work until 1977. What changed these laws was less the ballot than the "
            "payroll. Offices, schools and hospitals were short of staff in the boom years, and they hired wives, many of whom "
            "had worked until then without pay on a farm or in a family shop. A woman with wages of her own, and from the later 1960s with a legal contraceptive pill, was a different person to argue with at "
            "the kitchen table. When marchers filled the streets of Paris and Rome after 1970, the newspapers called it a "
            "sudden revolt.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "Which finding would most weaken the author's argument?",
             "Hardly more wives earned wages away from home in 1970 than in 1950",
             [("Most women who marched in Paris and Rome were under thirty-five years old",
               "Their age says nothing about whether wages or votes had made the change possible."),
              ("Few women sat in the parliaments of France and West Germany in 1960",
               "This would help the author, who thinks that the vote did little by itself."),
              ("Some employers of the 1960s paid women less than men for the same work",
               "They did. Unequal pay gave working women one more reason to protest and fits the argument.")],
             "The author's chain runs from wages of one's own to demands for new laws. If wives had stayed as they were, unpaid at "
             "home, on the farm or in the shop, the first link would be missing."),
            ("eu_coldwar", "source_analysis",
             "How did the position of women in the Soviet bloc in the same years compare with the one described here?",
             "Far more of them had full-time jobs, but they still did nearly all of the housework",
             [("They had won equal rights in law, and men had taken over half of the housework",
               "The laws did proclaim equality. The shopping, cooking and cleaning stayed with women."),
              ("They were kept out of paid work by law, so that they would raise more children",
               "Communist states wanted women as workers, as well as mothers, and built nurseries."),
              ("They could vote in free elections but could not train as doctors or engineers",
               "It was closer to the reverse. Many became doctors and engineers, and no elections were free.")],
             "Communist governments counted on women's labor and paid for child care. Women there spoke of a double burden, a "
             "job followed by a second shift at home."),
            ("eu_coldwar", "source_analysis",
             "Which earlier book had already argued that women's dependence was made by society and not by nature?",
             "Simone de Beauvoir's The Second Sex, published in Paris in 1949",
             [("Jean-Jacques Rousseau's Émile, published in 1762",
               "Rousseau argued the opposite: that nature meant women to please and depend on men."),
              ("Sigmund Freud's The Interpretation of Dreams, published in Vienna in 1899",
               "Freud wrote about the unconscious mind. Feminists of the 1970s often argued with his ideas about women."),
              ("Friedrich Nietzsche's Thus Spoke Zarathustra, published in the 1880s",
               "Nietzsche attacked ideas of equality and had little good to say of the women's movement.")],
             "De Beauvoir wrote that one is not born a woman but becomes one. Her book gave the movement of the 1970s many of "
             "its ideas, as the jobs and wages in the passage gave it many of its members."),
        ],
    },
    # ------------------------------------------------------------------ Unit 3, with a map
    {
        "id": "westphalia-map", "difficulty": "hard",
        "source": several("After the Thirty Years' War", [
            figure(M.europe_1648(shade={"Dutch Republic": 1, "Brandenburg-Prussia": 2}, key={1: "State A", 2: "State B"},
                                 names=NAMED_1648)),
            text("From the peace treaty",
                 "[A]ll and every one of the Electors, Princes and States of the Roman Empire, are so establish'd and confirm'd in "
                 "their antient Rights, Prerogatives, Libertys, Privileges, free exercise of Territorial Right, as well "
                 "Ecclesiastick, as Politick ...: that they never can or ought to be molested therein by any whomsoever upon any "
                 "manner of pretence. ... Above all, it shall be free perpetually to each of the States of the Empire, to make "
                 "Alliances with Strangers [foreigners] for their Preservation and Safety; provided, nevertheless, such Alliances be "
                 "not against the Emperor, and the Empire ... .",
                 "Peace of Westphalia, treaty signed at Münster, October 24, 1648, in an old English translation (original "
                 "spelling). The Roman Empire here is the Holy Roman Empire."),
        ]),
        "questions": [
            ("eu_absolutism", "causation",
             "The words quoted from the treaty help most to explain which fact about the German lands for the next 150 years?",
             "They stayed divided among hundreds of rulers, each with wide powers of his own",
             [("They became the core of a strong monarchy governed from Vienna",
               "The Habsburgs built such a monarchy in their own lands. The treaty blocked it in the rest of Germany."),
              ("They returned to one church, since rulers had to share the emperor's faith",
               "The rulers' rights are \"Ecclesiastick, as Politick.\" Catholic, Lutheran and Calvinist lands remained."),
              ("They were governed by France and Sweden, the two that had gained most",
               "Both gained land and influence in Germany, but the princes went on ruling.")],
             "Each prince could now settle religion in his land within limits, keep an army and sign treaties abroad. The empire "
             "lived on as a loose body until 1806, and the old hope of a united Christendom faded."),
            ("eu_reformation", "source_analysis",
             "State A on the map was recognized as independent in 1648. From whom had it won its independence?",
             "The king of Spain, against whom it had been fighting since the 1560s",
             [("The king of France, whose Protestant subjects had founded it as a refuge",
               "Huguenots found refuge there, mostly later. France had been its ally against Spain."),
              ("The king of Sweden, who had conquered it early in the Thirty Years' War",
               "Swedish armies fought in Germany and never ruled the Low Countries."),
              ("The king of England, who had held it since the time of Elizabeth I",
               "Elizabeth sent troops to help the rebels, but she turned down the offer of their crown.")],
             "A is the Dutch Republic, which Spain recognized in a treaty of its own in January 1648. The revolt against Philip II began as a fight over taxes, old rights and the "
             "persecution of Calvinists, and it lasted, with one truce, for eighty years."),
            ("eu_absolutism", "causation",
             "The lands of state B lay scattered from the Rhine to the Baltic. How did its rulers make it a great power over the next hundred years?",
             "They built a large standing army and a civil service to collect the taxes for it",
             [("They won colonies overseas and lived on the profits of the sugar trade",
               "Its few forts for trade on the coast of West Africa earned little and were sold to the Dutch."),
              ("They gave an elected parliament control of the army in return for money",
               "They did the reverse and pushed the noble assemblies aside to raise taxes on their own."),
              ("They joined their lands to Poland under one crown and one set of laws",
               "The duchy of Prussia had owed homage to Poland and broke free of it in 1657 and 1660.")],
             "B is Brandenburg-Prussia. Its nobles accepted taxes and served as officers, and in return they kept their power "
             "over the peasants. By 1740 it had one of the largest armies in Europe for its size."),
        ],
    },
]
