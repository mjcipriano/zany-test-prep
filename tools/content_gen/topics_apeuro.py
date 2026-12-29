"""Source sets for the topics of AP European History that had few questions or none (see topics.py).

Each set is a source and three questions, as on the exam. Texts were cut by script from Project Gutenberg
editions first published in 1930 or earlier, or from documents of the United States government; a cut is marked
"..." and an explanation added by us stands in square brackets. A passage "written for this app" is ours, and
every date and number in it was looked up. Sources: docs/fact-checks/v321-apeuro.md.
"""
from __future__ import annotations

from . import history_maps as M
from .topics import figure, image, several, table, text

OURS = "Written for this app in the style of a modern historian"

UNITS_1_TO_3 = [
    # ------------------------------------------------------------------ Unit 1
    {
        "id": "folly-monks", "difficulty": "medium",                                      # 1.3
        "source": text(
            "Folly Looks at the Monks",
            "[A] great part [of the monks and friars] build so much on their ceremonies and petty traditions of men that they "
            "think one heaven is too poor a reward for so great merit, little dreaming that the time will come when Christ, not "
            "regarding any of these trifles, will call them to account for His precept of charity. One shall show you a large "
            "trough full of all kinds of fish; another tumble you out so many bushels of prayers; another reckon you so many "
            "myriads of fasts ... ; another brags he has not touched a penny these three score years without two pair of gloves at "
            "least upon his hands.",
            "Desiderius Erasmus, a Dutch priest and scholar, The Praise of Folly, first printed in 1511, translated from the "
            "Latin by John Wilson, 1668. The speaker is Folly herself."),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "What is the main fault that Erasmus finds with the monks?",
             "They put rules and outward acts ahead of love for other people",
             [("They have given up prayer and fasting to live in comfort at court",
               "The passage piles up their prayers and fasts. The fault lies in what they expect to gain from them."),
              ("They teach that good works are useless and that faith alone saves",
               "That is closer to what Luther taught a few years later. These monks count on their works."),
              ("They laugh at simple Christians who hope to go to heaven",
               "They are sure of heaven themselves. They think that \"one heaven is too poor a reward\" for them.")],
             "Christ will ask them about \"His precept of charity,\" and they will have only fish, fasts and gloves to show."),
            ("eu_renaissance", "source_analysis",
             "The passage is best understood in the context of which movement?",
             "Christian humanism, which used the new learning to call the church back to the Gospels",
             [("Civic humanism, which urged educated Italians to serve their city in public life",
               "Civic humanism was about politics. The subject here is what makes a good Christian."),
              ("The Catholic Reformation, in which the pope had just reformed the monks at the Council of Trent",
               "The Council of Trent opened in 1545, more than thirty years after the book."),
              ("The Enlightenment, which hoped to put reason in the place of religion",
               "That came two centuries later, and Erasmus judges the monks by the teaching of Christ.")],
             "Erasmus used his command of ancient texts in the service of religious reform. In 1516 he published the New "
             "Testament in Greek."),
            ("eu_reformation", "source_analysis",
             "In the 1520s Martin Luther went further than this passage. Which position was new?",
             "The vows of a monk earned him no merit with God at all",
             [("Some of the clergy were ignorant, greedy or vain",
               "Erasmus says as much here, and many had said it before him."),
              ("The monks needed stricter rules and longer fasts",
               "Luther wanted the opposite. He told monks and nuns that they were free to leave."),
              ("A Christian had no duty to care for the poor",
               "Luther taught that a person who has faith will do good to others freely.")],
             "Erasmus mocked the abuse of vows and stayed in the Catholic Church. Luther rejected the idea behind them, because he "
             "held that no one is saved by works."),
        ],
    },
    {
        "id": "ferdinand-new-prince", "difficulty": "medium",                             # 1.5
        "source": text(
            "Almost a New Prince",
            "We have in our time Ferdinand of Aragon, the present King of Spain. He can almost be called a new prince, because he "
            "has risen, by fame and glory, from being an insignificant king to be the foremost king in Christendom ... . In the "
            "beginning of his reign he attacked Granada, and this enterprise was the foundation of his dominions. ... [H]e held the "
            "minds of the barons of Castile occupied in thinking of the war and not anticipating any innovations; thus they did "
            "not perceive that by these means he was acquiring power and authority over them. He was able with the money of the "
            "Church and of the people to sustain his armies ... . Further, always using religion as a plea ... he devoted himself "
            "with pious cruelty to driving out and clearing his kingdom of the Moors.",
            "Niccolò Machiavelli, The Prince, written about 1513, translated from the Italian by W. K. Marriott, 1908. Granada, "
            "the last Muslim state in Spain, fell in 1492."),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "Which practice of the \"new monarchies\" does the passage describe most fully?",
             "Weakening the great nobles while building an army under royal control",
             [("Calling the nobles together to approve each new law and tax",
               "The barons are kept busy so that they will not notice what they are losing."),
              ("Handing the provinces to the nobles in return for their loyalty",
               "That would have made the barons stronger. Ferdinand gained power \"over them.\""),
              ("Selling royal land to pay for soldiers hired abroad",
               "The army was paid for \"with the money of the Church and of the people.\"")],
             "The war against Granada distracted the barons and gave the king an army, and the king came out of it with more "
             "authority than any of them."),
            ("eu_renaissance", "source_analysis",
             "Machiavelli says that Ferdinand was \"always using religion as a plea.\" How does he judge this?",
             "As a useful tool of power, whatever the king himself believed",
             [("As a sin for which Spain will one day be punished",
               "Machiavelli gives no such warning. He holds the king up as an example to other rulers."),
              ("As proof that Ferdinand put the faith above his own interests",
               "A plea is an excuse. The passage is about what the king gained."),
              ("As a mistake that turned the church against the king",
               "The church helped to pay for his armies.")],
             "Machiavelli asks what works. The phrase \"pious cruelty\" shows that he saw the religious reason and the harm at once "
             "and still counted the policy a success."),
            ("eu_reformation", "causation",
             "Which later ruler used religion to strengthen the crown in the most similar way?",
             "Henry VIII, who made himself head of the church and took the monasteries' land",
             [("Charles V, who accepted that German princes could choose the religion of their own lands",
               "The settlement of 1555 made the princes stronger and the emperor weaker."),
              ("Philip II, whose measures against heresy helped to set off a revolt in the Netherlands",
               "There his religious policy cost the crown half of the Low Countries."),
              ("Henry IV of France, who changed his own faith and granted toleration to the Huguenots",
               "He gave way on religion to end a civil war. He did not use it against his nobles.")],
             "Like Ferdinand, Henry VIII gained both money and authority through a religious policy, and he kept his nobles loyal by "
             "selling them much of the land."),
        ],
    },
    {
        "id": "gama-calicut", "difficulty": "easy",                                       # 1.6, 1.7
        "source": text(
            "What Brought You Here?",
            "[T]he captain-major sent one of the convicts to Calecut, and those with whom he went took him to two Moors from Tunis, "
            "who could speak Castilian and Genoese. The first greeting that he received was in these words: \"May the Devil take "
            "thee! What brought you hither?\" They asked what he sought so far away from home, and he told them that we came in "
            "search of Christians and of spices. They said: \"Why does not the King of Castile, the King of France, or the "
            "Signoria of Venice send hither?\" He said that the King of Portugal would not consent to their doing so, and they "
            "said he did the right thing.",
            "Journal kept by an unnamed member of Vasco da Gama's crew, on the landing at Calicut in India, May 1498, translated "
            "from the Portuguese by E. G. Ravenstein, 1898. The Signoria was the government of Venice."),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "The answer \"in search of Christians and of spices\" is good evidence that the voyage",
             "had both religious and commercial aims",
             [("was paid for by the pope and led by missionaries",
               "It was a royal voyage under a sea captain. Priests came along, but they did not direct it."),
              ("was meant to find new farmland for poor Portuguese families",
               "Nobody in the passage speaks of land or settlers."),
              ("had been blown off course and reached India by accident",
               "The sailor knows exactly what he came for.")],
             "The Portuguese hoped to find Christian allies in the East and to buy pepper and other spices without paying "
             "middlemen."),
            ("eu_renaissance", "source_analysis",
             "What does the meeting with two merchants from Tunis show about Calicut in 1498?",
             "It was already part of a wide trading network",
             [("It had never before been visited by people from outside India",
               "The two men were from North Africa and spoke two European languages."),
              ("It had just been conquered by the Ottoman sultan",
               "The Ottomans never ruled this coast. The merchants were there to trade."),
              ("It was supplied by Venetian ships that sailed around Africa",
               "The merchants ask why Venice does not send ships, so none had come.")],
             "Muslim merchants had long carried goods between India, Arabia and North Africa. Da Gama found a new way into an old "
             "trade."),
            ("eu_renaissance", "causation",
             "The king of Portugal \"would not consent\" to rivals sending ships. Which agreement supported his claim?",
             "The Treaty of Tordesillas, which divided the lands overseas between Portugal and Spain",
             [("The Peace of Augsburg, which let each German prince choose the religion of his state",
               "That settled a quarrel inside the Holy Roman Empire, in 1555."),
              ("The Concordat of Bologna, which gave the king of France a say over church offices",
               "That was a bargain between France and the pope, in 1516."),
              ("The Peace of Utrecht, which gave Britain trading rights in Spain's American colonies",
               "That came in 1713, more than two centuries later.")],
             "In 1494 the two crowns agreed on a line west of the Cape Verde Islands. Lands to the east of it were to be Portugal's."),
        ],
    },
    {
        "id": "grotius-seas", "difficulty": "hard",                                       # 1.7, 3.5
        "source": text(
            "A Lawyer on the Open Sea",
            "My intention is to demonstrate briefly and clearly that the Dutch—that is to say, the subjects of the United "
            "Netherlands—have the right to sail to the East Indies, as they are now doing, and to engage in trade with the people "
            "there. I shall base my argument on the following most specific and unimpeachable axiom of the Law of Nations ... : "
            "Every nation is free to travel to every other nation, and to trade with it. God Himself says this speaking through "
            "the voice of nature; and inasmuch as it is not His will to have Nature supply every place with all the necessaries of "
            "life, He ordains that some nations excel in one art and others in another.",
            "Hugo Grotius, a Dutch lawyer, The Freedom of the Seas, 1609, translated from the Latin by Ralph Van Deman Magoffin, "
            "1916. Grotius had defended the Dutch East India Company after it seized a Portuguese ship in Asian waters."),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "How should a historian use the fact that Grotius worked for the Dutch East India Company?",
             "As a reason to ask whose interest his general rule of law served",
             [("As proof that the company wanted free trade for every nation in Asia",
               "Where it had the power, the company kept the trade in spices for itself."),
              ("As a reason to leave the book out, since a paid lawyer tells us nothing true",
               "A paid argument is still good evidence of how a state defended its trade."),
              ("As proof that the courts of the Netherlands had ruled against the company",
               "Grotius wrote to defend the seizure. Nothing here says that a Dutch court condemned it.")],
             "The rule sounds universal, and in 1609 it helped the merchants who wished to break into a rival's trade. Both things "
             "can be true."),
            ("eu_renaissance", "source_analysis",
             "Which claim was Grotius answering?",
             "Portugal's claim that discovery and grants from the pope gave it the eastern trade",
             [("Spain's claim that its American silver could be carried only in Spanish ships",
               "The passage is about the East Indies, not about the silver fleets of the Atlantic."),
              ("France's claim that the Huguenots had no right to settle in its colonies",
               "That was a question of religion inside the French empire."),
              ("England's claim that only the owner of a coast could tax the ships that landed there",
               "Grotius is defending the right to sail and to trade, not the right to escape a tax.")],
             "In later chapters he denies that the Portuguese hold the East by discovery, by the pope's gift or by war."),
            ("eu_absolutism", "causation",
             "Which later policy went most directly against the rule that Grotius states?",
             "England's Navigation Acts, which kept Dutch ships out of its colonial trade",
             [("The shelter that Dutch towns gave to Huguenots who fled from France after 1685",
               "That policy welcomed people. It put no limit on trade or travel."),
              ("Britain's repeal of the Corn Laws, which let in cheap foreign grain",
               "This opened British ports to other nations, as Grotius would have wished."),
              ("The recognition of the Dutch Republic as an independent state in 1648",
               "The Peace of Westphalia settled who ruled the Netherlands, not who might trade.")],
             "From 1651 Parliament reserved much of the trade with its colonies to English ships. The law was aimed at the Dutch, and "
             "war with them followed in 1652."),
        ],
    },
    {
        "id": "las-casas-islands", "difficulty": "medium",                                # 1.8
        "source": text(
            "The Emptied Islands",
            "The Spaniards first assaulted the innocent Sheep [the people of the islands] ... like most cruel Tygers, Wolves and "
            "Lions hunger-starv'd, studying nothing, for the space of Forty Years, after their first landing, but the Massacre of "
            "these Wretches ... that of Three Millions of Persons, which lived in Hispaniola itself, there is at present but the "
            "inconsiderable remnant of scarce Three Hundred. Nay the Isle of Cuba ... lies now uncultivated, like a Desert, and "
            "intomb'd in its own Ruins.",
            "Bartolomé de las Casas, a Spanish friar, A Brief Account of the Destruction of the Indies, written in 1542 for the court "
            "of Charles V and printed in 1552, in an English translation of 1689 (original spelling)"),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "Las Casas presented this account to the court of Charles V. What was he most likely asking for?",
             "Laws to protect Indigenous people from the Spanish colonists",
             [("An order that every Spaniard give up the colonies and go home",
               "He wanted the conquered peoples treated justly and converted in peace. He did not ask for the empire to end."),
              ("Money for a new war against the Portuguese in Brazil",
               "The passage blames Spaniards, not Portugal."),
              ("The right of the friars to run the gold mines for the church",
               "He attacks those who worked people to death. He was not seeking a share.")],
             "The king issued the New Laws in 1542, which forbade the enslavement of Indigenous people. Many colonists resisted them."),
            ("eu_renaissance", "causation",
             "Many historians think that the passage leaves out the greatest cause of death on the islands. Which cause?",
             "Smallpox and other diseases brought from Europe",
             [("A long drought that had turned the fields of Cuba into a desert",
               "\"Like a Desert\" here means empty of people. Cuba had not dried up."),
              ("Wars among the islanders that had begun before Columbus came",
               "Wars like these had been going on for a long time and had not emptied the islands."),
              ("A shortage of food as the population grew too fast after 1492",
               "The population was collapsing in these years, not growing.")],
             "Violence and forced labor killed many, as he says. Epidemics killed far more, and hunger and overwork made people less "
             "able to survive them. His figure of three million for one island is also thought to be much too high."),
            ("eu_renaissance", "causation",
             "What did colonists in the Caribbean increasingly do as the population shown in the passage fell?",
             "They bought enslaved Africans to work their land",
             [("They gave up sugar and went back to fishing",
               "Sugar spread through the Caribbean in the next two centuries."),
              ("They paid high wages to bring in Spanish farm workers",
               "Few Europeans would do such work, and planters looked for labor that they could force."),
              ("They handed the islands over to the pope",
               "The Spanish crown kept its islands. The church had missions there, not a government.")],
             "The demand for labor after the deaths of so many Indigenous people was one of the main causes of the Atlantic slave trade."),
        ],
    },
    {
        "id": "sugar-and-ships", "difficulty": "medium",                                  # 1.9, 3.4
        "source": text(
            "Sugar and the Ships",
            "Sugar did not need slavery in order to grow. It needed people who could be worked at night, through the harvest, for as "
            "long as they lasted, and few free men would do that twice. The planters of Brazil first tried the labor of local "
            "peoples, who died of new diseases or slipped away into a country that they knew. Africans were bought instead, as they "
            "had been for the sugar islands off the African coast. By the time the last ships sailed, in the 1860s, about twelve and "
            "a half million people had been put on board, and nearly two million of them had died at sea. Europe noticed the sugar "
            "more than the ships. What had been a medicine and a prince's luxury in 1500 was stirred into the tea of English "
            "laborers three hundred years later.",
            OURS),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "According to the author, why did the planters of Brazil turn to enslaved Africans?",
             "They wanted workers who could be driven hard and could not easily escape",
             [("Only African farmers knew how sugarcane had to be planted and cut",
               "The author says nothing of special skill. Local peoples were tried first."),
              ("Royal laws protected the local peoples, and most planters were afraid to break them",
               "The passage gives disease and flight as the reasons, not the law."),
              ("So many free Europeans came to Brazil that wages rose too high",
               "\"Few free men would do that twice.\" The planters could not get them at all.")],
             "The work was so hard that people had to be forced to do it, and those who knew the country could run away into it."),
            ("eu_absolutism", "causation",
             "The last two sentences support which broader statement about Europe in the 1700s?",
             "New habits of consumption depended on forced labor far away",
             [("Goods from overseas were still bought only by princes and nobles",
               "The tea of English laborers shows how far sugar had spread by 1800."),
              ("Most Europeans had given up sugar as a protest against slavery",
               "Some people in Britain did so around 1791, but the author says that Europe hardly noticed the ships."),
              ("Europe had begun to grow all the sugar that it needed at home",
               "Sugar beets were grown on a large scale only in the 1800s.")],
             "Sugar, tobacco and coffee became everyday goods, and most of them were grown by enslaved people."),
            ("eu_renaissance", "causation",
             "The trade described here is best seen as part of which larger change?",
             "Commerce moved from the Mediterranean to the Atlantic",
             [("The cities of Italy took control of the trade with the New World",
               "They were left to one side. Lisbon, Seville, Amsterdam and London gained."),
              ("Europe's trade with Asia ended as American goods took its place",
               "The trade with Asia grew in the same centuries, and tea is an example."),
              ("The crowns of Europe left trade overseas to run itself without rules",
               "Under mercantilism, states chartered companies, taxed cargoes and shut out rivals.")],
             "Ships that carried people and sugar across the Atlantic enriched the ports of Portugal, Britain, France and the "
             "Netherlands."),
        ],
    },
    # ------------------------------------------------------------------ Unit 2
    {
        "id": "orange-anabaptists", "difficulty": "hard",                                 # 2.2, 2.3, 2.4
        "source": text(
            "The Shopkeepers Who Would Not Swear",
            "[C]ertain residents, living there, said to be Anabaptists, have at divers times indicated to us by way of complaint, "
            "that you daily molest them ... prohibiting them from opening their shops, under the pretext that they refuse to render "
            "the oath in such form as other citizens; ... and since the aforesaid people offer to bear, in equity, all burdens, "
            "together with other citizens ... we think that you are doing very unjustly, in not letting them live in peace and "
            "quietness, according to the dictates of their conscience ... . [I]t does not behoove you, in particular, to concern "
            "yourselves with any one's conscience, as far as there is nothing done that might tend to any one's offense.",
            "William of Orange, leader of the Dutch revolt against Spain, to the magistrates of Middelburg, July 16, 1578, in "
            "Thieleman van Braght's Martyrs Mirror, translated from the Dutch by Joseph F. Sohm"),
        "questions": [
            ("eu_reformation", "causation",
             "Why were Anabaptists most likely distrusted in a city such as Middelburg in the 1570s?",
             "They would not swear oaths or carry weapons, and the city was at war",
             [("They would not pay the taxes that other citizens paid",
               "They \"offer to bear, in equity, all burdens.\""),
              ("They wished to bring back Philip II and the authority of the pope",
               "Catholic rulers had put many Anabaptists to death. They had no reason to want them back."),
              ("They were officials of the Calvinist church and had grown too powerful",
               "They stood outside the Calvinist church. It was the magistrates who took its side.")],
             "Most Anabaptists held that Christ had forbidden oaths and violence. To their neighbors this looked like a refusal to "
             "share in the defense of the city."),
            ("eu_reformation", "source_analysis",
             "Which statement best sums up William's reason for leaving the Anabaptists alone?",
             "Belief is no business of a city while people do their share and harm no one",
             [("All Protestants must join in one church before the war against Spain can be won",
               "He does not ask the Anabaptists to join another church."),
              ("The Anabaptists are right about oaths, and other citizens should follow their example",
               "He takes no side on whether they are right. He says that it is their own affair."),
              ("A council may punish false belief, but only after a fair trial before judges",
               "He tells the magistrates that they have no concern with \"any one's conscience.\"")],
             "He draws a line between conduct, which a council may judge, and conscience, which it may not. He also needed every "
             "taxpayer that he could keep."),
            ("eu_absolutism", "source_analysis",
             "How did the Dutch Republic that came out of this revolt differ most from France after 1685?",
             "It usually left religious minorities in peace, while France outlawed Protestant worship",
             [("It made the Catholic faith the religion of the state, while France turned to Calvinism",
               "This is the reverse of what happened."),
              ("It drove its Jews and Anabaptists out, while France opened its cities to both of them",
               "Amsterdam was known as a refuge for Jews and for many Protestant groups."),
              ("It had one law and one church in every province, while France let each town choose",
               "The Dutch provinces kept their own laws. Louis XIV was the one who wanted a single faith.")],
             "In 1685 Louis XIV revoked the Edict of Nantes. Many Huguenots fled to the Dutch Republic, where private worship was "
             "seldom disturbed."),
        ],
    },
    {
        "id": "orgaz-burial", "difficulty": "medium",                                     # 2.7
        "source": image(
            "apeuro-orgaz", "A Miracle in Toledo",
            "A tall painting with a rounded top, in two halves. Below, a row of about twenty men in black with white ruffs stands "
            "behind two figures in stiff robes of gold, one young and one an old bishop with a white beard, who bend to lower a dead "
            "man in dark armor. A small boy points at them, a friar in gray stands on the left, and a priest in a thin white robe "
            "looks up. Above, among gray clouds, an angel with yellow robes rises toward a woman in red and blue and a half-naked man, "
            "who kneel before a figure in white at the very top. Crowds of small figures fill the clouds. The figures in the upper half "
            "are long, thin and twisted, and there is no ground or distance.",
            "El Greco, The Burial of the Count of Orgaz, painted for a parish church in Toledo, Spain, 1586–1588. The count, who died in "
            "1323, had left money to the church. A legend said that two saints came down from heaven to bury him."),
        "questions": [
            ("eu_reformation", "source_analysis",
             "Which feature of the painting is most typical of Mannerism?",
             "Stretched figures crowded into a space that could not be real",
             [("Exact perspective that leads the eye to one point on a tiled floor",
               "That is a mark of the earlier Renaissance. Here there is hardly any floor or distance to be seen."),
              ("A quiet scene of family life, small enough to hang in a merchant's house",
               "Such pictures were a Dutch taste of the 1600s. This one fills a chapel wall with a miracle."),
              ("Bare white walls with no pictures of saints or miracles",
               "That describes a Calvinist church, not a style of painting.")],
             "Mannerist painters gave up the calm balance of the High Renaissance. They used long bodies, odd light and crowded space "
             "to make a strong effect."),
            ("eu_reformation", "source_analysis",
             "The painting supports which teaching that the Council of Trent had confirmed?",
             "Good works and the prayers of saints help a soul to reach heaven",
             [("Faith alone saves, and a person's good deeds count for nothing",
               "That was Luther's teaching. The count is honored here for what he gave."),
              ("God decided who would be saved before the world began",
               "This was Calvin's emphasis. In the picture the saints plead for the count."),
              ("Each believer can understand the Bible without the help of the church",
               "Priests, a bishop and a friar stand at the center of the scene.")],
             "The count gave generously, two saints bury him, and Mary and John the Baptist kneel to plead for his soul. Protestants "
             "rejected each of these ideas."),
            ("eu_reformation", "source_analysis",
             "The men in black are portraits of leading men of Toledo in the painter's own day. What was the likely effect on people in "
             "the church?",
             "An old miracle seemed to happen in their own city and their own time",
             [("The leading families of the city seemed to refuse the count any honor",
               "They attend his funeral with grave and thoughtful faces."),
              ("A religious story was turned into a joke about the rich",
               "Nothing in the picture mocks the men. They witness something holy."),
              ("Laypeople learned that they should stay away from the sacraments",
               "The church wanted the opposite. Here laymen of the city stand right beside the miracle.")],
             "Catholic leaders wanted religious art to move ordinary worshippers. Familiar faces brought the miracle near."),
        ],
    },
    {
        "id": "bernini-square", "difficulty": "easy",                                     # 2.7
        "source": text(
            "The Arms of the Square",
            "When Pope Alexander VII wanted a proper entrance to Saint Peter's, his architect, Gian Lorenzo Bernini, gave him two "
            "curved rows of giant columns, four deep, that reach out from the church around an open space. They were compared to the "
            "arms of a mother. It is worth asking whom she hoped to hold. By then the popes had lost much of Germany, all of "
            "Scandinavia and nearly all of Britain, and in 1648 the powers had made peace at Westphalia without heeding the pope's "
            "protest. What was left was spectacle. A pilgrim who came out of the narrow streets into that light, and saw the pope as a "
            "tiny figure in a far window, did not need a word of Latin to feel where the center of the world was supposed to be. At "
            "Versailles another ruler would soon use stone in the same way.",
            OURS),
        "questions": [
            ("eu_reformation", "source_analysis",
             "What is the author's main point about the square?",
             "It was a show of greatness by a church that had lost much of its power",
             [("It was built because too many pilgrims were coming to Rome to fit inside",
               "The author speaks of what a pilgrim felt, not of a need for room."),
              ("It celebrated the return of northern Europe to the Catholic faith",
               "The north did not return. The author lists the lands that had been lost."),
              ("It was copied from the palace that the king of France had built at Versailles",
               "The order is the other way round. Versailles came \"soon\" afterward.")],
             "\"What was left was spectacle.\" The list of lost lands comes just before that sentence and explains it."),
            ("eu_reformation", "source_analysis",
             "Which feature of Baroque art does the passage bring out?",
             "The use of great size and drama to stir the person who looks",
             [("The honest picture of poor people at their daily work",
               "Realist painters of the 1800s made that their subject."),
              ("The calm, exact copying of small Roman temples",
               "The columns come from Roman models, but the point here is their size and sweep."),
              ("The bare plainness that lets a worshipper think of God alone",
               "Calvinists wanted plain churches. The popes of this time did not.")],
             "Giant columns, a sudden open space and a far-off figure in a window all work on the feelings."),
            ("eu_absolutism", "source_analysis",
             "Which fact would best support the comparison in the last sentence?",
             "Louis XIV had a great hall painted with his own victories",
             [("Louis XIV ended the toleration that the Huguenots had been given",
               "That shows how he used law and force in religion. The comparison is about buildings."),
              ("Louis XIV sold public offices in order to pay for his wars",
               "This is true, but it concerns money. It says nothing about display."),
              ("Louis XIV came to the throne when he was only four years old",
               "His age in 1643 has no bearing on how he used stone and paint.")],
             "The Hall of Mirrors at Versailles, like the square in Rome, was meant to make visitors feel the greatness of the man at "
             "its center."),
        ],
    },
    # ------------------------------------------------------------------ Unit 3
    {
        "id": "putting-out", "difficulty": "easy",                                        # 3.3
        "source": text(
            "A Bag of Wool at the Door",
            "On Mondays the clothier's man came up the lane with a packhorse and left a bag of wool at each door. By Saturday he "
            "expected it back as yarn or cloth, and he paid by the piece. The wool was never the weaver's. Neither was the finished "
            "cloth. But the loom stood in the weaver's own front room, his wife and children spun beside him, and when the hay was "
            "ready he could leave the loom and cut it. The town guilds hated the arrangement, because a village weaver had sworn no "
            "oath to them and kept none of their rules. Merchants liked it for the same reason. It spread widely in the 1700s, and a "
            "great deal of Europe's cloth was made this way before anyone thought of putting all the looms under one roof.",
            OURS),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "How did this way of making cloth differ most from work in a later factory?",
             "Families worked at home and largely set their own hours",
             [("The workers owned the wool and sold the cloth themselves",
               "\"The wool was never the weaver's,\" and neither was the cloth."),
              ("The workers earned the same wage each day, whatever they made",
               "They were paid by the piece."),
              ("Children were kept away from the work until they had grown up",
               "In the passage the children spin beside their father.")],
             "The weaver could leave the loom for the hay. A factory bell would put an end to that."),
            ("eu_absolutism", "causation",
             "Why did the town guilds object to the system?",
             "It let merchants avoid their rules about who could make cloth and how",
             [("It used machines that only the richest guild masters could buy",
               "A village loom was an old and simple machine."),
              ("It made cloth so costly that townspeople went without it",
               "Merchants used village labor because it was cheap."),
              ("It forced guild masters to leave the towns and take up work on farms in the country",
               "It moved the work to the villages. It did not move the masters.")],
             "Guilds controlled training, quality and numbers inside the town walls. A weaver in a village was out of their reach."),
            ("eu_absolutism", "causation",
             "The spread of this system is best seen as part of which longer change?",
             "Work and trade were slipping free of old controls and serving wider markets",
             [("Peasants in western Europe were being tied more tightly to their lords' land",
               "That was happening east of the Elbe River. In the west serfdom had mostly gone."),
              ("Governments were taking over the cloth trade and fixing all its prices",
               "The system was run by private merchants."),
              ("Villages were cutting themselves off from towns and making only what they used",
               "Village cloth was made for merchants, who sold it far away.")],
             "The merchant with the packhorse connected a cottage to buyers in other countries, and neither guild nor lord stood "
             "between them."),
        ],
    },
    {
        "id": "smith-consumer", "difficulty": "medium",                                   # 3.4, 4.3
        "source": text(
            "What Trade Is For",
            "Consumption is the sole end and purpose of all production; and the interest of the producer ought to be attended to, only "
            "so far as it may be necessary for promoting that of the consumer. The maxim is so perfectly self-evident, that it would be "
            "absurd to attempt to prove it. But in the mercantile system, the interest of the consumer is almost constantly sacrificed "
            "to that of the producer ... . In the restraints upon the importation of all foreign commodities which can come into "
            "competition with those of our own growth or manufacture, the interest of the home consumer is evidently sacrificed to that "
            "of the producer.",
            "Adam Smith, a Scottish philosopher, An Inquiry into the Nature and Causes of the Wealth of Nations, London, 1776"),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "What would a defender of the mercantile system most likely have answered?",
             "Limits on imports keep gold at home and make the state stronger than its rivals",
             [("Limits on imports lower the prices that people pay for bread and cloth",
               "They raise prices, which is just what Smith complains of."),
              ("Limits on imports give foreign merchants a fair share of the home market",
               "They were meant to keep foreign merchants out."),
              ("Limits on imports remove the main reason for wars between states",
               "Mercantile rivalry led to several wars, among them the Anglo-Dutch wars.")],
             "Mercantilists thought of trade as a contest among states. They wanted to sell more than they bought and to keep the "
             "difference in gold and silver."),
            ("eu_absolutism", "causation",
             "Which policy is the best example of the \"restraints\" that Smith attacks?",
             "Britain's ban on printed cottons from India, which protected its own weavers",
             [("The low duties that the Dutch charged on goods entering their ports",
               "Low duties made imports cheap, which helped the consumer."),
              ("The loans that the Bank of England made to the crown in time of war",
               "They paid for armies and fleets. They kept no foreign goods out."),
              ("The plan of French economists to let grain move freely between provinces",
               "This was a plan to remove restraints, and Smith admired its authors.")],
             "The laws of 1700 and 1721 shut out printed Indian cottons that people wanted to buy, for the benefit of British makers of "
             "wool, linen and silk."),
            ("eu_enlightenment", "source_analysis",
             "How does the passage reflect the wider thought of the Enlightenment?",
             "It takes an old policy, tests it by reason and asks whom it serves",
             [("It holds that long custom is a better guide than argument",
               "Edmund Burke thought so. Smith calls the custom of his day a mistake."),
              ("It teaches that feeling, not calculation, should decide such questions",
               "That belongs to the Romantic reaction. Smith is weighing interests."),
              ("It rests the rights of the consumer on the will of the king",
               "He appeals to a truth that he calls \"self-evident\" and not to royal authority.")],
             "Like other writers of the time, he looks for a general principle and measures existing institutions against it."),
        ],
    },
    {
        "id": "vienna-1683", "difficulty": "hard",                                        # 3.6
        "source": text(
            "Who Came to Vienna",
            "For two months in the summer of 1683 the Ottoman army dug its way toward the walls of Vienna. The emperor had left the "
            "city. What saved it was an army of Poles, Austrians, Bavarians, Saxons and others under the Polish king, John Sobieski, "
            "which came down from the hills on September 12 and broke the siege in a day. Preachers called it a victory of the cross. "
            "The king who bore the title \"Most Christian\" had sent nothing. Louis XIV had been fighting the emperor's friends for years "
            "and was pleased to see him busy in the east. In the years that followed, the Habsburgs took Hungary from the sultan, and "
            "their empire turned its face down the Danube. Poland, which had led the rescue, was carved up by its neighbors a century "
            "later. One of the three was Austria.",
            OURS),
        "questions": [
            ("eu_absolutism", "source_analysis",
             "Why does the author mention Louis XIV?",
             "To show that the interests of states now counted for more than religion",
             [("To show that France had grown too weak to send an army so far",
               "France had the largest army in Europe. Louis chose not to help."),
              ("To show that Catholic rulers still acted together against a common enemy",
               "The greatest Catholic king stood aside, so this is the opposite of the point."),
              ("To show that the French and the Poles had planned the rescue in secret",
               "The passage says that France \"had sent nothing.\"")],
             "A Catholic king was glad of a Muslim attack on a Catholic emperor. After 1648 the balance of power shaped alliances more "
             "than faith did."),
            ("eu_enlightenment", "causation",
             "Which development followed most directly from the change in the Habsburg lands that the author describes?",
             "The Habsburgs ruled many peoples along the Danube and looked less to Germany",
             [("The Holy Roman Empire became a single strong state with its capital at Vienna",
               "The German princes kept the freedom that they had won in 1648."),
              ("The Ottoman Empire took back Hungary and besieged Vienna a third time",
               "The siege of 1683 was the last. After it the Ottomans lost ground."),
              ("Spain and Austria were joined again under one Habsburg ruler",
               "A Bourbon prince became king of Spain in 1700, and Europe fought to keep the great crowns apart.")],
             "With Hungary added, Habsburg power rested on lands along the Danube. Germans were only one of its many peoples."),
            ("eu_absolutism", "causation",
             "Why could Poland not defend itself a century after it had saved Vienna?",
             "Its nobles could block taxes and laws, so its kings had no strong army",
             [("Its kings had taken away the nobles' privileges and lost their support",
               "The nobles kept their privileges, and that was the trouble."),
              ("Its rulers had spent the wealth of the country on colonies overseas",
               "Poland had no overseas empire."),
              ("Its people had turned Protestant and lost their Catholic allies",
               "Poland stayed mainly Catholic, and faith did not decide the partitions.")],
             "Polish kings were elected, and a single member could stop the business of the assembly. Prussia, Russia and Austria, which "
             "all had strong rulers and large armies, divided the country between 1772 and 1795."),
        ],
    },
]

UNITS_4_TO_6 = [
    # ------------------------------------------------------------------ Unit 4
    {
        "id": "spectator-coffee", "difficulty": "easy",                                   # 4.5, 4.3
        "source": text(
            "Three Thousand Copies a Day",
            "My Publisher tells me, that there are already Three Thousand of them distributed every Day: So that if I allow Twenty "
            "Readers to every Paper ... I may reckon about Threescore thousand Disciples in London and Westminster ... . It was said of "
            "Socrates, that he brought Philosophy down from Heaven, to inhabit among Men; and I shall be ambitious to have it said of "
            "me, that I have brought Philosophy out of Closets and Libraries, Schools and Colleges, to dwell in Clubs and Assemblies, at "
            "Tea-tables, and in Coffee-houses. I would therefore in a very particular Manner recommend these my Speculations to all "
            "well-regulated Families, that set apart an Hour in every Morning for Tea and Bread and Butter.",
            "Joseph Addison, in The Spectator, a daily paper, London, March 12, 1711 (original capitals). Threescore thousand is 60,000."),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "Addison guesses that each copy has twenty readers. What does this suggest about reading in London in 1711?",
             "Papers were passed around and read in shared places",
             [("Most families could afford to buy a paper every day",
               "If each family bought its own, there would not be twenty readers to a copy."),
              ("Only scholars at the universities cared for the news",
               "He says that he wants to bring ideas out of \"Schools and Colleges.\""),
              ("The government printed the paper and gave it away",
               "Addison has a publisher, who sells the paper. It was a private business.")],
             "One copy in a coffeehouse served many customers. A paper could reach far more people than bought it."),
            ("eu_enlightenment", "source_analysis",
             "What was Addison trying to do with his paper?",
             "Carry ideas and good manners to people outside the world of scholars",
             [("Persuade families to give up tea and other foreign luxuries",
               "He wants his paper to be served up with the tea."),
              ("Print the debates of Parliament for voters who lived far away",
               "He speaks of philosophy and says nothing of Parliament."),
              ("Defend the old universities against the new clubs",
               "He wants philosophy to leave the colleges and \"dwell in Clubs.\"")],
             "He compares himself to Socrates and names the new places where people met and talked: clubs, tea tables and "
             "coffeehouses."),
            ("eu_absolutism", "causation",
             "Tea tables and coffeehouses point to which change in European life?",
             "Goods from overseas trade were creating new social habits",
             [("Families were spending less on their homes and more on churches",
               "People of the 1700s spent more on their homes, on china, mirrors and curtains."),
              ("Guilds had gained control of what people did in their free time",
               "Guilds ruled trades. A coffeehouse was open to any man with a penny."),
              ("Nobles had closed their doors, so only the poor still met in public",
               "Nobles and merchants met more than ever, in clubs, theaters and salons.")],
             "Tea came from China and coffee from Arabia. New goods brought new meeting places, and talk about "
             "politics and ideas came with them."),
        ],
    },
    {
        "id": "horatii-oath", "difficulty": "medium",                                     # 4.5
        "source": image(
            "apeuro-horatii", "An Oath in Paint",
            "A large painting. On the left three young men in Roman helmets and armor stand side by side with their legs apart and stretch "
            "out their arms. In the middle a gray-haired man in a red cloak holds up three swords before them. On the right three women in "
            "pale robes sit slumped together with bowed heads and closed eyes, and one of them holds two small children. Behind the "
            "figures are three plain round arches on heavy columns, dark inside. The floor is paved with squares, the light is clear, and "
            "every figure has a sharp outline.",
            "Jacques-Louis David, The Oath of the Horatii, painted in 1784 and 1785 for the king of France. Three brothers swear to their "
            "father to fight for Rome. One of their sisters is to marry a man on the enemy's side."),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "Which description fits the style of the painting?",
             "Neoclassical: clear outlines, plain space and a story from ancient Rome",
             [("Baroque: swirling movement, deep shadow and a saint in ecstasy",
               "Nothing swirls here. The figures stand as still as statues."),
              ("Rococo: soft colors, playful lovers and a garden in bloom",
               "This was the light courtly style that David's plain, serious picture replaced."),
              ("Romantic: a stormy landscape and one lonely figure lost in feeling",
               "There is no landscape, and the men act together.")],
             "Artists of the later 1700s turned to Greece and Rome for models of simplicity and virtue."),
            ("eu_enlightenment", "source_analysis",
             "Which idea of the time does the contrast between the two sides of the picture express?",
             "A citizen owes more to the common good than to private feeling",
             [("A ruler receives his power from God and answers to no one on earth",
               "There is no king and no sign from heaven in the scene."),
              ("War is a crime that both sides will regret",
               "The women grieve, but the men's resolve fills the center and the light."),
              ("Women should be given the same duties in the state as men",
               "The picture keeps the sexes apart: men act, and women mourn.")],
             "Straight, rigid lines mark the men and drooping curves the women. The brothers choose the state over family ties, a virtue "
             "that writers of the Enlightenment admired in the Romans."),
            ("eu_revolution", "source_analysis",
             "The painting was made for the king. Why could it still please revolutionaries a few years later?",
             "Its heroes looked like citizens ready to die for their country",
             [("Its three brothers were portraits of leaders of the Jacobins",
               "It was finished in 1785, before there were any Jacobins."),
              ("It had been hidden by the king until the crowd found it in 1789",
               "It was shown in public in 1785 and was a great success."),
              ("It showed the common people rising against the nobles",
               "The brothers are fighting for their city against another city.")],
             "A picture can take on new meanings. After 1789 people who spoke of the nation and of sacrifice saw their own ideals in it. "
             "David himself joined the Revolution and voted for the king's death."),
        ],
    },
    {
        "id": "beccaria-torture", "difficulty": "medium",                                 # 4.3, 4.6
        "source": text(
            "Pain Is No Judge",
            "The law which ordains the use of torture is a law which says to men: \"Resist pain ... I command you to accuse yourselves, and "
            "to speak the truth between the laceration of your muscles and the dislocation of your bones.\" ... Torture is a certain method "
            "for the acquittal of robust villains and for the condemnation of innocent but feeble men. See the fatal drawbacks of this "
            "pretended test of truth—a test, indeed, that is worthy of cannibals; a test which the Romans, barbarous as they too were in "
            "many respects, reserved for slaves alone.",
            "Cesare Beccaria, a nobleman of Milan, On Crimes and Punishments, published without his name in 1764, translated from the "
            "Italian by James Anson Farrer, 1880"),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "How does Beccaria argue against torture in this passage?",
             "He reasons that it does not find the truth",
             [("He quotes the Bible to show that it is a sin",
               "He makes no use of Scripture here."),
              ("He shows that it costs the courts too much money",
               "Cost is not mentioned. He is concerned with truth and justice."),
              ("He tells the story of a famous man who died of it",
               "He speaks of strong and weak men in general, not of a single case.")],
             "Torture is meant to find the truth. He points out that it frees the strong and condemns the weak, whether or not they are "
             "guilty."),
            ("eu_enlightenment", "source_analysis",
             "Why did Beccaria most likely keep his name off the book?",
             "Rulers and courts might punish such an open attack on the law",
             [("Educated readers would laugh at a book about criminals",
               "Educated readers all over Europe admired it."),
              ("Most of the book was copied from a Roman law code",
               "The passage criticizes the Romans. The argument is his own."),
              ("He was defending a practice that other writers had already condemned",
               "He was attacking torture, not defending it.")],
             "Censorship was real in 1764. Many books of the Enlightenment appeared without the author's name or with a false place of "
             "printing."),
            ("eu_enlightenment", "causation",
             "Prussia and Austria both ended judicial torture in the 1700s. What does this show about enlightened absolutism?",
             "Rulers made the state more rational without giving up their own power",
             [("Rulers let elected assemblies write the criminal law",
               "Frederick II and Maria Theresa made these changes by their own orders."),
              ("Rulers acted only after revolutions at home had forced them to change the law",
               "The changes in both states came before 1789."),
              ("Rulers left the law alone and spent their money on the arts",
               "Law reform was one of the things that enlightened rulers cared about most.")],
             "Such rulers took from the philosophes what made government more orderly and humane. They did not share their authority."),
        ],
    },
    # ------------------------------------------------------------------ Unit 5
    {
        "id": "burke-india", "difficulty": "hard",                                        # 5.2
        "source": text(
            "Birds of Prey and Passage",
            "The Tartar invasion was mischievous; but it is our protection that destroys India. ... Young men (boys almost) govern there, "
            "without society and without sympathy with the natives. They have no more social habits with the people than if they still "
            "resided in England,—nor, indeed, any species of intercourse, but that which is necessary to making a sudden fortune, with a "
            "view to a remote settlement. ... Every rupee of profit made by an Englishman is lost forever to India. ... England has erected "
            "no churches, no hospitals, no palaces, no schools; England has built no bridges, made no high-roads, cut no navigations "
            "[canals], dug out no reservoirs.",
            "Edmund Burke, speech in the British House of Commons, December 1, 1783, for a bill to put the East India Company under "
            "commissioners named by Parliament. The Tartars were earlier conquerors of India."),
        "questions": [
            ("eu_revolution", "source_analysis",
             "What was Burke's purpose in drawing this picture of British rule?",
             "To persuade Parliament that the Company could not be trusted to govern India",
             [("To persuade Parliament that India should be given its independence at once",
               "The bill would have changed who controlled the Company. It would not have ended British rule."),
              ("To win new taxes in Britain that would pay for schools and canals in India",
               "He lists what was never built in order to shame the Company. He asks for no such tax."),
              ("To show that the French would have made better rulers of India than the British",
               "He compares the British with earlier Asian conquerors, not with the French.")],
             "Each charge, from the boys in power to the missing bridges, supports the claim that a trading company was no fit government."),
            ("eu_revolution", "causation",
             "Which event had done most to create the situation that Burke attacks?",
             "The Company's victory at Plassey, after which it gained the taxes of Bengal",
             [("The great rebellion of Indian soldiers, after which the crown took over",
               "That was in 1857 and 1858. In Burke's day the Company still ruled."),
              ("The loss of the American colonies, which sent thousands of settlers to India",
               "Burke complains that the British do not settle. They make a fortune and go home."),
              ("The defeat of the Dutch, which gave the Company the spice islands",
               "The Dutch kept the East Indies. Britain's gains were on the mainland of India.")],
             "Clive won at Plassey in 1757, and in 1765 the Mughal emperor gave the Company the right to collect the revenue of Bengal. "
             "Merchants had become rulers."),
            ("eu_revolution", "causation",
             "What does the passage show about the growth of world trade in the 1700s?",
             "A company founded for trade could end by ruling millions of people",
             [("Asian rulers had closed their ports, so that trade had to be done through London",
               "The Company traded inside India and ruled part of it."),
              ("Europe's states had agreed not to compete with one another in Asia",
               "Britain, France and the Dutch had fought over Asian trade for a century."),
              ("Wealth flowed mainly from Britain to India, where it was spent on public works",
               "\"Every rupee of profit ... is lost forever to India.\" The wealth went the other way.")],
             "Rivalry among European companies ended with Britain in control of much of India and the Dutch in control of the East Indies."),
        ],
    },
    {
        "id": "two-companies", "difficulty": "medium",                                    # 5.2
        "source": text(
            "Nutmeg and Cotton",
            "For most of two centuries the largest business in the world was Dutch. Between 1602 and 1796 the Dutch East India Company sent "
            "nearly a million people to Asia in 4,785 ships. Its nearest rival, the English company, sent 2,690. The Dutch had come for "
            "nutmeg, cloves and pepper, and they held the islands where the best of these grew by force, against other Europeans and "
            "against the people who lived there. The English were pushed out of the spice islands early and made do with cotton cloth from "
            "India. It turned out to be the better prize. Everyone in Europe could wear cotton, and nobody needed more nutmeg. By the 1780s "
            "the English company was taxing Bengal and the Dutch one was deep in debt. It was wound up before the century was out.",
            OURS),
        "questions": [
            ("eu_revolution", "source_analysis",
             "How does the author explain why the English company did better in the end?",
             "It sold goods for which there was a far larger market",
             [("It sent more ships and more people to Asia than the Dutch",
               "The Dutch sent 4,785 ships and the English 2,690."),
              ("It treated Asian peoples as equals and never used force",
               "The author says nothing of the kind, and the English took Bengal by force."),
              ("It joined with the Dutch to drive the French out of Asia",
               "The two companies were rivals throughout.")],
             "\"Everyone in Europe could wear cotton, and nobody needed more nutmeg.\""),
            ("eu_revolution", "source_analysis",
             "Which fact best supports the claim that the Dutch held the spice islands \"by force\"?",
             "In 1621 the company killed or drove out most people of the nutmeg islands",
             [("In 1602 the Dutch government gave the company the sole right to Dutch trade in Asia",
               "That kept other Dutch merchants out. It is not evidence of how the islands were held."),
              ("In 1609 a Dutch lawyer published a book which said that the sea was free to all nations",
               "This was an argument, and it points away from holding a place by force."),
              ("In 1652 the company set up a station at the Cape of Good Hope to supply its ships",
               "True, but the Cape is in southern Africa and grew no spices.")],
             "The conquest of the Banda Islands was one of the most violent acts of the Dutch company, and it secured the world's supply of "
             "nutmeg."),
            ("eu_revolution", "causation",
             "What was the result, by about 1800, of the rivalry that the author describes?",
             "Britain dominated India, and the Dutch kept the East Indies",
             [("The Dutch ruled Bengal, and Britain held the trade in spices",
               "This turns the outcome round."),
              ("France had driven out both companies and ruled southern India",
               "France lost its power in India in the Seven Years' War."),
              ("Both companies had given up Asia for the sugar trade of the Caribbean",
               "The Dutch state took over its company's lands in Asia, and the British went on expanding.")],
             "The Dutch company ended in 1799, but its territories became a Dutch colony, today's Indonesia."),
        ],
    },
    {
        "id": "walpole-victories", "difficulty": "easy",                                  # 5.3
        "source": text(
            "Bells for Every Victory",
            "Instead of the glorious and ever-memorable year 1759, as the newspapers call it, I call it this ever-warm and victorious year. "
            "We have not had more conquest than fine weather: one would think we had plundered East and West Indies of sunshine. Our bells "
            "are worn threadbare with ringing for victories. ... I don't know a word of news less than the conquest of America. Adieu! "
            "yours ever. ... You shall hear from me again if we take Mexico or China before Christmas.",
            "Horace Walpole, writer and member of the British Parliament, letter to a friend, October 21, 1759, a few days after London "
            "heard that Quebec had been taken from the French in the Seven Years' War"),
        "questions": [
            ("eu_revolution", "source_analysis",
             "What is Walpole's attitude toward the news?",
             "He is pleased by the victories and makes fun of the excitement",
             [("He is sorry, because he had hoped that France would win",
               "He says \"we\" and calls the year victorious."),
              ("He is certain that the newspapers have invented the victories",
               "He laughs at the newspapers' language, not at their facts."),
              ("He is angry that Britain has not yet attacked Mexico and China",
               "That is a joke. So many places have fallen that these might be next.")],
             "Bells \"worn threadbare\" and stolen sunshine are playful exaggerations by a man who shares the public's good mood."),
            ("eu_revolution", "causation",
             "What did Britain gain by the end of this war?",
             "The leading place in North America and India in place of France",
             [("The lands in France that English kings had held in the Middle Ages",
               "Britain took no provinces of France. Its gains were overseas."),
              ("A promise from Spain to close its American colonies",
               "Spain gave Florida to Britain and kept its large empire in America."),
              ("A share in the government of the Dutch Republic",
               "The Dutch stayed out of this war.")],
             "By the peace of 1763 France gave up Canada and kept only trading posts in India."),
            ("eu_revolution", "causation",
             "How did the cost of the war lead to trouble for both countries?",
             "Britain taxed its American colonies, and France sank deeper into debt",
             [("Britain sold its colonies in India, and France bought them",
               "British power in India grew quickly after the war."),
              ("Britain gave up its navy, and France took control of the sea",
               "Britain kept the strongest navy in the world."),
              ("Britain raised no new taxes, and France ended the tax privileges of its nobles",
               "Britain did raise new taxes, and French nobles kept most of their privileges until 1789.")],
             "New taxes helped to set off the American Revolution. France joined that war too, and its debts forced the king to call the "
             "Estates General."),
        ],
    },
    {
        "id": "vienna-1815", "difficulty": "medium",                                      # 5.7
        "source": figure(M.europe_1815(shade={"Netherlands": 1, "Prussia": 2}, key={1: "State A", 2: "State B"},
                                       names=("United Kingdom", "France", "Spain", "Austria", "Russia", "Ottoman Empire"))),
        "questions": [
            ("eu_revolution", "causation",
             "At the Congress of Vienna, states A and B both gained land on or near the border of France. Why?",
             "To put stronger neighbors in the way of another French advance",
             [("To reward them for having fought on Napoleon's side to the end",
               "Prussia had fought against him, and the Dutch lands had been part of his empire."),
              ("To give France partners with whom it could rule western Europe",
               "The powers wanted to hold France in, not to help it."),
              ("To let the people of the Rhineland choose their own government",
               "Nobody in the Rhineland was asked. The powers drew the borders themselves.")],
             "State A, the Netherlands, was joined to Belgium, and state B, Prussia, was given the Rhineland. Together they closed the roads "
             "that French armies had used."),
            ("eu_revolution", "causation",
             "Which people had most reason to be disappointed by the borders on the map?",
             "Italians and Poles who had hoped for a national state",
             [("Russians who had wanted to keep out of central Europe",
               "Russia gained most of Poland. Its ruler was pleased with that."),
              ("Austrians who had wanted a share in the affairs of Italy",
               "Austria received Lombardy and Venetia in the north of Italy."),
              ("British merchants who had wanted a peace that was good for trade",
               "Peace and command of the sea suited British trade very well.")],
             "The Congress cared about balance and lawful rulers, not about nations. Italy stayed divided, and Poland stayed under Russia, "
             "Prussia and Austria."),
            ("eu_industry", "causation",
             "Which later event first undid the arrangement that the powers had made for state A?",
             "The Belgian revolt of 1830",
             [("The Crimean War of 1853 to 1856",
               "That war broke the Concert of Europe, but it left state A as it was."),
              ("The unification of Italy in 1861",
               "Italy lies far to the south, and state A had no part in it."),
              ("The Decembrist revolt of 1825",
               "That was a rising of Russian officers, and it failed.")],
             "Catholic Belgians rose against the Dutch king. The powers accepted an independent Belgium in the 1830s, the first large change to "
             "the settlement in the west."),
        ],
    },
    {
        "id": "wordsworth-preface", "difficulty": "medium",                               # 5.8
        "source": text(
            "Why Write About Shepherds?",
            "Low and rustic life was generally chosen because in that situation the essential passions of the heart find a better soil in "
            "which they can attain their maturity, are less under restraint, and speak a plainer and more emphatic language ... and lastly, "
            "because in that situation the passions of men are incorporated with the beautiful and permanent forms of nature. ... For all "
            "good poetry is the spontaneous overflow of powerful feelings.",
            "William Wordsworth, English poet, preface to Lyrical Ballads, 1800. He is explaining why so many of his poems are about "
            "country people."),
        "questions": [
            ("eu_revolution", "source_analysis",
             "Which belief of the Romantics does the passage express?",
             "Feeling and nature are better guides than polish and learning",
             [("The best poems follow the rules of Greek and Roman writers",
               "That was a Neoclassical rule. Wordsworth wants plain speech and strong feeling."),
              ("Science will one day explain the passions of the heart",
               "He says nothing of science. The passions are for the poet to express."),
              ("The purpose of poetry is to teach respect for rank",
               "He looks for wisdom among shepherds and not among the great.")],
             "He links simple people, strong passions and the \"permanent forms of nature.\" A few lines later he adds that a good poet "
             "must also have thought long and deeply."),
            ("eu_revolution", "source_analysis",
             "Against which way of thinking was Wordsworth reacting most directly?",
             "The Enlightenment's trust in reason and in rules of taste",
             [("The Realists' interest in factories, slums and the working day",
               "Realism came half a century later."),
              ("Rousseau's belief that people are corrupted by polite society",
               "Wordsworth agreed with this. Rousseau was an inspiration to the Romantics."),
              ("The Methodists' belief that religion should touch the heart",
               "Methodist feeling was part of the same turn toward emotion.")],
             "Writers of the 1700s had prized wit, order and polish. \"Spontaneous overflow\" is a challenge to all three."),
            ("eu_industry", "causation",
             "Which change in Britain gave Wordsworth's choice of subject a special meaning?",
             "Mills and enclosure were breaking up the country life that he praised",
             [("Farm workers had just been given the right to vote",
               "Most farm workers waited until 1884 for the vote."),
              ("Nobles had given most of their land away to the villagers who worked on it",
               "Enclosure did the opposite. It turned common land into private fields."),
              ("Schools had taught nearly every villager to read poetry",
               "Many villagers in 1800 could not read. His readers were mostly from the middle class.")],
             "Romantic writers often looked back to the country or to the past as cities and factories grew around them."),
        ],
    },
    {
        "id": "wesley-fields", "difficulty": "easy",                                      # 5.8
        "source": text(
            "Sermons in the Open Air",
            "John Wesley was a clergyman of the Church of England who had been taught that a sermon belongs in a church. In the spring of "
            "1739, near Bristol, he preached in the open air to anyone who would stop. Coal miners came. Few of them went to church, and few "
            "churchmen had troubled to look for them. Wesley spoke of sin and forgiveness, and some of his hearers wept. His followers, whom "
            "their neighbors called Methodists, met in small groups, sang hymns and looked after one another when they were ill. Educated "
            "people found it all embarrassing. They had been told that theirs was an age of reason, and here were grown men in tears. But "
            "Wesley was as orderly as any philosopher. He wrote out rules for his members, and each carried a ticket with his or her name on it.",
            OURS),
        "questions": [
            ("eu_revolution", "source_analysis",
             "According to the passage, why did Methodism appeal to people such as the miners?",
             "It came to them and spoke to their feelings",
             [("It promised them higher wages and shorter hours",
               "Wesley spoke of sin and forgiveness. Wages are not mentioned."),
              ("It was the official church of the English state",
               "The official church had neglected them. Wesley worked at its edge."),
              ("It told them that reason could prove the Bible false",
               "Wesley was a believer, and he wanted others to believe.")],
             "\"Few churchmen had troubled to look for them.\" Wesley went to where they were, and his message moved them."),
            ("eu_revolution", "causation",
             "How is the spread of Methodism connected with Romanticism?",
             "Both gave new value to strong feeling",
             [("Both hoped to bring England back to the Catholic faith",
               "Methodism was a Protestant movement."),
              ("Both were led by scientists who had lost their faith",
               "Wesley was a clergyman, and Romantic writers looked to feeling, not to science."),
              ("Both wanted the government to ban public meetings",
               "Methodists lived by public meetings.")],
             "Religious revival and Romantic art were two forms of the same turn toward the heart in the 1700s."),
            ("eu_enlightenment", "source_analysis",
             "Which phrase shows that the author sees Wesley as partly a man of his own century?",
             "\"as orderly as any philosopher\"",
             [("\"grown men in tears\"",
               "This is what set Methodism against the taste of the age."),
              ("\"Coal miners came\"",
               "This tells us who listened, not how Wesley thought."),
              ("\"a sermon belongs in a church\"",
               "This is the older rule that Wesley broke.")],
             "The author ends with Wesley's rules and his members' tickets. He was methodical in an age that admired method."),
        ],
    },
    # ------------------------------------------------------------------ Unit 6
    {
        "id": "smiles-self-help", "difficulty": "medium",                                 # 6.7, 6.9
        "source": text(
            "Help from Within",
            "The spirit of self-help is the root of all genuine growth in the individual; and, exhibited in the lives of many, it "
            "constitutes the true source of national vigour and strength. Help from without is often enfeebling in its effects, but help "
            "from within invariably invigorates. ... [I]t is every day becoming more clearly understood, that the function of Government is "
            "negative and restrictive, rather than positive and active; being resolvable principally into protection—protection of life, "
            "liberty, and property. ... [N]o laws, however stringent, can make the idle industrious, the thriftless provident, or the "
            "drunken sober.",
            "Samuel Smiles, a Scottish writer, Self-Help, London, 1859"),
        "questions": [
            ("eu_industry", "source_analysis",
             "The passage is best described as an example of",
             "liberalism, which wanted the state to protect people and property and do little more",
             [("conservatism, which held that throne and altar must guide a weak human nature",
               "Smiles trusts individuals to guide themselves. He says nothing of king or church."),
              ("utopian socialism, which planned model communities where all would share",
               "Sharing in a planned community would be \"help from without.\""),
              ("Chartism, which hoped to improve workers' lives through the vote",
               "Smiles doubts that laws can do much, whoever votes for them.")],
             "The state's work is \"protection of life, liberty, and property.\" The rest is up to each person."),
            ("eu_industry", "source_analysis",
             "Which fact would a critic of Smiles most likely bring up?",
             "Laborers died young in towns whose drains no family could mend by itself",
             [("Savings banks and friendly societies had many thousands of working-class members",
               "Smiles would be glad of this. Workers were helping themselves."),
              ("Several leading factory owners had begun life as the sons of poor men",
               "Lives like these fill his book. They support his case."),
              ("Countries with strict laws against drinking still had many drunkards",
               "This agrees with his claim that laws cannot make \"the drunken sober.\"")],
             "Some problems of an industrial city cannot be solved by thrift and hard work. That was the case for sewers, inspectors and "
             "schools paid for by the public."),
            ("eu_industry", "causation",
             "How had the policy of British Liberals changed by 1911?",
             "They had set up state insurance for workers",
             [("They had cut the state back to the army and the law courts",
               "The state did far more in 1911 than in 1859."),
              ("They had brought back high tariffs to protect landowners",
               "Liberals stood for free trade and won the election of 1906 on it."),
              ("They had taken the mines and railways into public ownership",
               "This was done by Labour after 1945.")],
             "Late in the century many liberals decided that people could not be free while they were at the mercy of illness and bad trade. "
             "They moved from leaving things alone to acting."),
        ],
    },
    {
        "id": "zola-store", "difficulty": "easy",                                         # 6.3
        "source": text(
            "How to Sell a Mountain of Silk",
            "\"We don't need an enormous working capital; the sole effort we have to make is to get rid of the stock we buy as quickly as "
            "possible so as to replace it by other stock ... . In this way we can content ourselves with a very small profit; ... this will "
            "finish by representing millions when we can operate on large quantities of goods incessantly renewed.\" ...\n\n"
            "\"I quite understand,\" said he; \"you sell cheap in order to sell a quantity, and you sell a quantity in order to sell cheap. "
            "But you must sell, and I repeat my former question: Whom will you sell to?\"",
            "Émile Zola, The Ladies' Paradise, a novel, 1883, translated from the French by Ernest Alfred Vizetelly, 1895. The owner of a "
            "department store in Paris is speaking to a banker."),
        "questions": [
            ("eu_industry", "source_analysis",
             "What is the store owner's plan?",
             "To earn a little on each sale and sell a great deal",
             [("To sell a few fine things at a very high price",
               "He is content with \"a very small profit\" on each."),
              ("To keep goods in the store until their price goes up",
               "He wants to get rid of the stock \"as quickly as possible.\""),
              ("To lend money to his customers and live on the interest",
               "He is the one who wants money, and he asks the banker for it.")],
             "Low prices bring crowds, and quick sales turn the same money over again and again."),
            ("eu_industry", "causation",
             "Which development did most to make stores like this one possible?",
             "Factories and railways that could supply goods and bring in shoppers",
             [("Guild rules that let only one shop sell each kind of cloth",
               "Such rules had been abolished in France during the Revolution."),
              ("A fall in the number of people who lived in large cities",
               "Cities were growing fast, and the stores depended on it."),
              ("High taxes that kept women from working in shops",
               "Many of the workers in these stores were young women.")],
             "Mass production filled the shelves. Trains, omnibuses and wide new streets brought customers to them."),
            ("eu_industry", "causation",
             "What was one effect of the department store on life in European cities?",
             "Shopping became a leisure activity for the middle class",
             [("Workers could afford to give up factory work for farming",
               "People were moving from farms to cities and not the other way."),
              ("Small shops grew richer because they could copy its prices",
               "Many small shops could not match the prices and closed. Zola's novel tells their story too."),
              ("Women lost the freedom to walk about the city alone",
               "The store gave respectable women a place to go by themselves.")],
             "Fixed prices, window displays and free entry invited people to look as well as to buy. A consumer culture grew up around "
             "them."),
        ],
    },
    {
        "id": "bakunin-science", "difficulty": "hard",                                    # 6.7
        "source": text(
            "The Revolt of Life",
            "[T]he only mission of science is to enlighten life, not to govern it. The government of science and of men of science, even be "
            "they positivists, disciples of Auguste Comte, or, again, disciples of the doctrinaire school of German Communism, cannot fail to "
            "be impotent, ridiculous, inhuman, cruel, oppressive ... . What I preach then is, to a certain extent, the revolt of life "
            "against science, or rather against the government of science, not to destroy science—that would be high treason to humanity—but "
            "to remand it to its place so that it can never leave it again.",
            "Mikhail Bakunin, a Russian anarchist, God and the State, first published in 1882, after his death, in an early English "
            "translation"),
        "questions": [
            ("eu_industry", "source_analysis",
             "Bakunin's quarrel with the \"German Communism\" of Karl Marx was mainly over whether",
             "workers should take control of the state or do away with it",
             [("factories and land ought to stay in private hands",
               "Both men wanted to end private ownership of the means of production."),
              ("workers were treated unjustly under capitalism",
               "They agreed that workers were exploited."),
              ("the revolution would need the churches to win over the peasants",
               "Both rejected religion. The title of the book makes Bakunin's view plain.")],
             "Marx expected the workers to use the state for a time after the revolution. Bakunin thought that any government, even one of "
             "wise men, would become a new master."),
            ("eu_industry", "source_analysis",
             "On which point does the passage come closest to the views of liberals of the same period?",
             "Power over others is dangerous, however wise the people who hold it",
             [("Experts who have studied society should be given control of it",
               "This is just what Bakunin denies."),
              ("A constitution and an elected parliament are enough to keep people free",
               "Liberals thought so. Bakunin wanted no state at all."),
              ("Private property is the best safeguard of a person's independence",
               "Liberals held this view, and Bakunin rejected it.")],
             "Liberals such as John Stuart Mill feared unchecked power too, but they hoped to limit the state. Anarchists wanted to abolish it."),
            ("eu_wwi", "source_analysis",
             "Which later development would Bakunin's followers most likely have pointed to as proof that he was right?",
             "The rule of a single party in the name of Marxist theory in Soviet Russia",
             [("The growth of the Social Democrats into the largest party in the German parliament",
               "They sat in a parliament and did not yet govern anyone."),
              ("The defeat of the Paris Commune by the troops of the French government in 1871",
               "This shows the harshness of an ordinary state, not of rule by theorists."),
              ("The spread of free public schools across western Europe after 1870",
               "Schools spread knowledge. Bakunin had no quarrel with science as long as it did not rule.")],
             "Anarchists such as Emma Goldman came to see the Bolsheviks as the rulers whom Bakunin had warned of: men who claimed that their "
             "science of history gave them the right to command."),
        ],
    },
]

UNITS_7_AND_8 = [
    # ------------------------------------------------------------------ Unit 7
    {
        "id": "darwin-bernhardi", "difficulty": "hard",                                   # 7.4
        "source": several("Two Uses of an Idea", [
            text("Source 1",
                 "Nor could we check our sympathy, even at the urging of hard reason, without deterioration in the noblest part of our "
                 "nature. ... [I]f we were intentionally to neglect the weak and helpless, it could only be for a contingent [uncertain] "
                 "benefit, with an overwhelming present evil.",
                 "Charles Darwin, The Descent of Man, London, 1871"),
            text("Source 2",
                 "War is a biological necessity of the first importance, a regulative element in the life of mankind which cannot be "
                 "dispensed with, since without it an unhealthy development will follow, which excludes every advancement of the race ... . "
                 "The law of the stronger holds good everywhere. ... The weaker succumb.",
                 "Friedrich von Bernhardi, a retired German general, Germany and the Next War, 1911, translated by Allen H. Powles, 1912"),
        ]),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "What does Bernhardi do with the idea of natural struggle that Darwin will not do in Source 1?",
             "He treats it as a rule for how human beings ought to act",
             [("He denies that living things compete with one another",
               "He makes competition the law of all life."),
              ("He limits it to animals and leaves nations out of it",
               "He applies it above all to nations at war."),
              ("He uses it to ask for better care of the sick and the poor",
               "Care for the weak is what Darwin defends. Bernhardi says that they \"succumb.\"")],
             "Darwin describes struggle in nature and says that sympathy for the weak is the noblest part of us. Bernhardi turns a "
             "description of nature into a reason for war."),
            ("eu_nationalism", "source_analysis",
             "How should what the credit line says about Bernhardi affect a historian's use of Source 2?",
             "It shows what some officers thought, not what the German government had decided",
             [("It can be read as the official plan of the German government for war",
               "He had retired and wrote as a private person. Other evidence would be needed to show a plan."),
              ("It should be left out, since only a biologist can be a source on this subject",
               "The subject is how people used biology. A general is a very good witness to that."),
              ("It shows what German scientists had learned from their experiments",
               "He offers no experiment. He borrows the language of science.")],
             "A popular book by a well-known officer is good evidence of an outlook. It is weaker evidence of policy or of what most Germans "
             "believed."),
            ("eu_nationalism", "causation",
             "Arguments like the one in Source 2 were also used in this period to justify",
             "European rule over peoples in Africa and Asia",
             [("treaties that lowered tariffs between the great powers",
               "Free traders argued that nations gain by exchange, not by struggle."),
              ("the conferences on limiting war held at The Hague",
               "Bernhardi thought that the hope of ending war was a harmful dream."),
              ("the campaign to win the vote for women",
               "Suffragists argued from equal rights. Social Darwinists were more often against them.")],
             "Social Darwinism presented conquest as the natural victory of the \"stronger.\" It gave empire and racism the look of science."),
        ],
    },
    {
        "id": "freud-outrages", "difficulty": "medium",                                   # 7.5
        "source": text(
            "Three Blows to Human Pride",
            "Humanity, in the course of time, has had to endure from the hands of science two great outrages against its naive self-love. The "
            "first was when humanity discovered that our earth was not the center of the universe, but only a tiny speck in a world-system "
            "... . The second occurred when biological research robbed man of his apparent superiority under special creation, and rebuked "
            "him with his descent from the animal kingdom ... . But the third and most irritating insult is flung at the human mania of "
            "greatness by present-day psychological research, which wants to prove to the \"I\" that it is not even master in its own home.",
            "Sigmund Freud, a physician in Vienna, A General Introduction to Psychoanalysis, from lectures given between 1915 and 1917, "
            "English translation of 1920"),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "What is the third \"insult\" of which Freud speaks?",
             "Much of the mind works without our knowing it",
             [("Human beings are descended from other animals",
               "That is the second blow, \"his descent from the animal kingdom.\""),
              ("Illness of the mind is a punishment for sin",
               "Freud was looking for natural causes, not for sin."),
              ("Children know more about themselves than adults do",
               "He says that no \"I\" is master in its own home, young or old.")],
             "The conscious self, the \"I,\" believes that it is in charge. Freud held that hidden wishes and memories guide much of what "
             "people do."),
            ("eu_enlightenment", "source_analysis",
             "Which two scientists' work caused the first two \"outrages\"?",
             "Copernicus, then Darwin",
             [("Copernicus, then Einstein",
               "Einstein changed ideas of space and time, not the idea of human descent."),
              ("Galen, then Darwin",
               "Galen was an ancient physician. He did not move the earth from the center."),
              ("Galen, then Einstein",
               "Neither one fits. Galen wrote on the body and Einstein on physics.")],
             "Copernicus put the sun and not the earth at the center in 1543. Darwin applied evolution to human beings in 1871."),
            ("eu_nationalism", "source_analysis",
             "How do ideas like Freud's fit into European thought around 1900?",
             "They weakened the belief that people act by reason and can know themselves",
             [("They strengthened the belief that history moves toward perfect reason",
               "Freud stressed what is not reasonable in human beings."),
              ("They brought most scientists back to the teaching of the churches",
               "Freud was a critic of religion, and few scientists went that way."),
              ("They showed that Newton's laws could explain the mind completely",
               "Confidence of that kind was fading in these years.")],
             "Freud, Nietzsche and others drew attention to impulse and the irrational. Together with the new physics they shook the "
             "confidence of the century before."),
        ],
    },
    {
        "id": "nietzsche-madman", "difficulty": "hard",                                   # 7.5
        "source": text(
            "The Madman in the Market",
            "The insane man jumped into their midst and transfixed them with his glances. \"Where is God gone?\" he called out. \"I mean to tell "
            "you! We have killed him,—you and I! ... But how have we done it? How were we able to drink up the sea? Who gave us the sponge "
            "to wipe away the whole horizon? What did we do when we loosened this earth from its sun? Whither does it now move? ... Is there "
            "still an above and below?\" ... \"I come too early,\" he then said, \"I am not yet at the right time. This prodigious event is still "
            "on its way ... .\"",
            "Friedrich Nietzsche, German philosopher, The Joyful Wisdom, 1882, translated by Thomas Common, 1910. The people in the "
            "marketplace \"did not believe in God\" and had been laughing at the madman."),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "What does the madman most likely mean when he says \"We have killed him\"?",
             "Modern Europeans have stopped building their lives on belief in God",
             [("The churches had been closed by law in most of Europe",
               "Churches were open. He speaks of a change in what people believe."),
              ("A scientific discovery of that year had proved that there is no God",
               "He names no discovery, and the event is \"still on its way.\""),
              ("Wars between Christian nations had become more cruel than before",
               "War is not his subject here.")],
             "He is describing what had happened to European culture. Science, criticism and modern habits had taken from religion its old place "
             "at the center."),
            ("eu_nationalism", "source_analysis",
             "The listeners do not believe in God either. Why does the madman still think that they have not understood?",
             "They have not seen how much else rested on that belief",
             [("They are secretly religious and afraid to say so in public",
               "The credit line says that they \"did not believe in God.\""),
              ("They think that science will soon bring religion back",
               "Nothing of the kind is said. They laugh at the question."),
              ("They blame him, and not themselves, for the loss of faith",
               "They blame nobody. They do not see that anything has been lost.")],
             "Without the sun there is no \"above and below.\" The madman sees that everything held in place by the old faith is now loose, and the "
             "crowd is only amused."),
            ("eu_nationalism", "source_analysis",
             "How did Nietzsche differ most from positivists such as Auguste Comte?",
             "He doubted that science could give life a new and certain foundation",
             [("He believed that society passes through stages toward perfect knowledge",
               "This was Comte's belief."),
              ("He thought that philosophy should copy the methods of physics",
               "That is close to positivism. Nietzsche turned to instinct, will and art."),
              ("He hoped that the churches would recover their authority over schools",
               "He was one of the sharpest critics of Christianity in his century.")],
             "Positivists expected science to take the place of religion and guide humanity forward. Nietzsche asked whether anything could, and "
             "his doubt became part of modernism."),
        ],
    },
    {
        "id": "wanderer-fog", "difficulty": "easy",                                       # 7.8
        "source": image(
            "apeuro-wanderer", "Above the Fog",
            "A painting of a man seen from behind. He stands alone on a dark, sharp rock in the middle of the picture, in a long dark green "
            "coat, with a walking stick in his right hand and wind in his reddish hair. Below him white fog fills the valleys, and the tops of "
            "other rocks and a few trees stick out of it like islands. Far away are blue hills, a tall block of rock and a pale, cloudy sky.",
            "Caspar David Friedrich, a German painter, Wanderer above the Sea of Fog, about 1818"),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "The painting is a good example of Romanticism mainly because it shows",
             "one person alone with his feelings before a vast nature",
             [("ordinary workers doing hard labor in a plain, honest way",
               "That is Realism. This man is not working."),
              ("a hero of ancient Rome giving up his life for the state",
               "That would suit Neoclassicism. The man wears modern clothes and serves no state here."),
              ("several sides of an object broken into flat shapes",
               "That is Cubism, about ninety years later.")],
             "Romantic artists valued emotion, the individual and the power of nature. Fog, height and distance bring out all three."),
            ("eu_nationalism", "source_analysis",
             "Why did Friedrich most likely paint the man from behind?",
             "So that we look out with him and imagine what he feels",
             [("So that the police could not tell who had sat for the picture",
               "Nothing suggests a crime or a secret."),
              ("So that we study his clothes and learn about his trade",
               "The coat tells us little. The view is what fills the picture."),
              ("So that nature seems small and easy to control",
               "The hills and the fog go on without end.")],
             "We cannot read his face, so we put our own thoughts in its place. The scene becomes an inner one."),
            ("eu_nationalism", "source_analysis",
             "How would a Realist painter of the 1850s most likely have changed this scene?",
             "By showing the people who worked in the valley",
             [("By adding angels and saints in the clouds above the man",
               "Realists painted what they could see. Courbet said that he could not paint an angel."),
              ("By making the rocks sharper and the storm more violent",
               "That would make it more Romantic."),
              ("By dressing the man as a Greek god on a mountain",
               "Realists rejected the gods and heroes of classical art.")],
             "Realists after 1848 turned away from lonely heroes and wild views. They painted peasants, workers and town life."),
        ],
    },
    {
        "id": "monet-station", "difficulty": "medium",                                    # 7.8
        "source": image(
            "apeuro-saint-lazare", "Steam under Glass",
            "A painting of the inside of a large railway station under a peaked roof of iron and glass. A dark locomotive stands on the right "
            "with a crowd of people beside it, and more cars wait on the left. Gray, white and blue smoke hides much of the roof and drifts out "
            "into the pale daylight at the open end, where tall buildings can just be made out. A lamp post stands in the middle. The paint is "
            "laid on in short strokes that can be seen. The people are a few dabs of color without faces.",
            "Claude Monet, Arrival of the Normandy Train, Gare Saint-Lazare, Paris, 1877. Monet painted the station twelve times that year."),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "Which feature of the painting is most typical of Impressionism?",
             "Quick strokes that catch light and smoke at one moment",
             [("Smooth paint that hides every mark of the brush",
               "That was the finish that the official art academy liked."),
              ("Careful portraits of important people in the front",
               "The people here are dabs of color."),
              ("A moral lesson told through characters from history",
               "Nothing is being taught. A train has come in.")],
             "Impressionists painted what the eye takes in at a glance, and light and air were as much their subject as the things in it."),
            ("eu_nationalism", "causation",
             "Monet's choice of subject shows how artists of the 1870s responded to",
             "the railways and cities that industry had built",
             [("the religious revival that followed the fall of Napoleon",
               "Nothing in the picture is religious."),
              ("the wish of the state for pictures of its victories",
               "No one ordered this painting, and France's last war, in 1870 and 1871, had been a defeat."),
              ("the return of nobles to their old estates in the country",
               "The scene is a public hall in the middle of a modern city.")],
             "Iron, glass, steam and crowds were the new sights of the century. Monet treated them as worth painting in their own right."),
            ("eu_nationalism", "source_analysis",
             "Many critics of the 1870s disliked pictures like this one. What was their usual complaint?",
             "The paintings looked like sketches, not finished art",
             [("The paintings copied the old masters too closely",
               "They broke with the old masters' finish and subjects."),
              ("The paintings called on the workers to rise against the rich",
               "Monet's picture has no political message."),
              ("The paintings were too much like the work of the camera",
               "The blur and the loose strokes were what upset people.")],
             "The name began as an insult. In 1874 a critic made fun of Monet's Impression, Sunrise. Later movements went even further from exact "
             "copying."),
        ],
    },
    {
        "id": "dickens-coketown", "difficulty": "easy",                                   # 7.8, 6.4
        "source": text(
            "Coketown",
            "It was a town of red brick, or of brick that would have been red if the smoke and ashes had allowed it ... . It was a town of "
            "machinery and tall chimneys, out of which interminable serpents of smoke trailed themselves for ever and ever, and never got "
            "uncoiled. It had a black canal in it, and a river that ran purple with ill-smelling dye ... . It contained several large streets "
            "all very like one another, and many small streets still more like one another, inhabited by people equally like one another, who "
            "all went in and out at the same hours, with the same sound upon the same pavements, to do the same work, and to whom every day was "
            "the same as yesterday and to-morrow, and every year the counterpart of the last and the next.",
            "Charles Dickens, Hard Times, a novel, 1854"),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "What does the repetition of \"the same\" and \"like one another\" do in this passage?",
             "It makes the reader feel how dull life in the town is",
             [("It shows that the workers of the town had won equal rights",
               "They are alike because the town has made them so. Nobody has won anything."),
              ("It proves that the author did not know the town well",
               "The town is invented, and the effect is planned."),
              ("It praises the good order that the factories have brought",
               "The \"ill-smelling\" river and the endless smoke are not praise.")],
             "The sentence goes on and on like the days that it describes."),
            ("eu_nationalism", "source_analysis",
             "The novel belongs with the literary Realism of the 1800s because it",
             "drew attention to the social problems of its own time",
             [("set its story in the castles of the Middle Ages",
               "Romantic novels often did so. This is a factory town of the 1850s."),
              ("followed the thoughts of one mind without any plot",
               "Modernist writers tried this in the 1900s."),
              ("treated smoke and machines as signs of a glorious future",
               "Dickens shows their cost.")],
             "Realist writers described ordinary people and the places where they lived, and many hoped to change what they described."),
            ("eu_industry", "source_analysis",
             "For a historian of industrial cities, what is the main limit of this passage as evidence?",
             "It is a novelist's invention, shaped to make readers feel anger or pity",
             [("It was written by someone who had never seen an industrial town",
               "Dickens had visited such towns. That is not the limit."),
              ("It was written a hundred years after the Industrial Revolution had ended",
               "It was written while industry was still growing."),
              ("It was paid for by factory owners who wanted to look good",
               "No factory owner would have paid for this picture.")],
             "It is strong evidence of how a famous writer saw such towns. For smoke, wages or deaths, a historian would turn to reports and "
             "figures as well."),
        ],
    },
    # ------------------------------------------------------------------ Unit 8
    {
        "id": "brooke-owen", "difficulty": "easy",                                        # 8.10, 8.2
        "source": several("Two Poets, Two Years of the War", [
            text("Source 1",
                 "If I should die, think only this of me:\nThat there's some corner of a foreign field\nThat is for ever England. There shall "
                 "be\nIn that rich earth a richer dust concealed;\nA dust whom England bore, shaped, made aware,\nGave, once, her flowers to "
                 "love, her ways to roam",
                 "Rupert Brooke, a British officer, \"The Soldier,\" written late in 1914. He died of an illness in April 1915, on the way to "
                 "the landings at Gallipoli in Turkey."),
            text("Source 2",
                 "If you could hear, at every jolt, the blood\nCome gargling from the froth-corrupted lungs ...\nMy friend, you would not tell "
                 "with such high zest\nTo children ardent for some desperate glory,\nThe old Lie: Dulce et decorum est\nPro patria mori.",
                 "Wilfred Owen, a British officer, \"Dulce et Decorum Est,\" written in 1917 and 1918. It describes a man killed by poison gas. "
                 "Owen was killed in November 1918. The Latin means \"It is sweet and proper to die for one's country.\""),
        ]),
        "questions": [
            ("eu_wwi", "source_analysis",
             "On which question do the two poems differ most sharply?",
             "Whether death in battle is noble",
             [("Whether Britain should have an empire",
               "Neither poem speaks of the empire."),
              ("Whether soldiers feel love for their homes",
               "Brooke writes of it, and Owen does not deny it."),
              ("Whether officers should write about the war",
               "Both men were officers, and both wrote.")],
             "Brooke turns the dead soldier into a piece of England. Owen calls the praise of such a death \"the old Lie.\""),
            ("eu_wwi", "causation",
             "What had happened between the writing of the first poem and the second that best explains the change?",
             "Trench warfare and gas had killed millions for little gain",
             [("Britain had been defeated and occupied by the German army",
               "Britain was never occupied, and it ended the war on the winning side."),
              ("The government had ordered its poets to write against the war",
               "Governments wanted the opposite."),
              ("Britain had changed sides and joined Germany",
               "It fought Germany from the first day to the last.")],
             "In 1914 many expected a short and glorious war. By 1917 the Somme and other battles had cost hundreds of thousands of lives for a "
             "few miles of mud."),
            ("eu_wwi", "causation",
             "Feelings like Owen's did most to shape which development in the 1920s?",
             "A distrust of patriotic slogans and of the old idea of progress",
             [("A wave of volunteers for new wars in Europe",
               "Most people wanted never to see such a war again."),
              ("A return to the cheerful confidence of the years before 1914",
               "That confidence was what the war had destroyed."),
              ("A general belief that science could do no harm",
               "Science had made the gas.")],
             "People spoke of a \"lost generation.\" Many writers and artists after the war were bitter, ironic and suspicious of grand words."),
        ],
    },
    {
        "id": "munitions-women", "difficulty": "medium",                                  # 8.10, 8.2
        "source": text(
            "Women in the Engineering Shops",
            "There are now 2,000,000 persons employed in munitions industries—exclusive of Admiralty work—of which one-third are women. ... "
            "Women before the war, to be sure, took part in factory life where such commodities as textiles, clothing, food, household goods, "
            "&c., were produced, but by consensus of opinion ... her presence in Engineering Works ... was considered in the pre-war period as "
            "unsuitable and undesirable. ... As soon as organized labour agreed that trade union rules and pre-war shop practice should be "
            "suspended for the duration of the war, women were rapidly initiated in the simple repetition processes of shell-making and "
            "shell-filling.",
            "L. K. Yates, The Woman's Part: A Record of Munitions Work, London, 1918"),
        "questions": [
            ("eu_wwi", "causation",
             "The change that Yates describes is best explained by which feature of the First World War?",
             "It was a total war, which used the labor of the whole population",
             [("It was fought mainly at sea, so few men had left their jobs",
               "Millions of men were in the armies on land. Their places had to be filled."),
              ("It was so short that factories had no time to change",
               "It lasted more than four years, and industry was rebuilt around it."),
              ("It was paid for by the colonies, so that Britain made few weapons",
               "The passage is about weapons made in Britain, on a scale never seen before.")],
             "Governments directed industry, rationed goods and called on women to do work that had been closed to them."),
            ("eu_wwi", "source_analysis",
             "What does the phrase \"suspended for the duration of the war\" suggest about the unions?",
             "They wanted the old rules back afterward",
             [("They had asked for women to be paid more than men",
               "Unions feared that cheaper female labor would pull men's wages down."),
              ("They had been abolished by the government in 1914",
               "They still existed and had to give their agreement."),
              ("They wanted women to run the unions after the war",
               "The phrase is about protecting the old rules, not about giving them up.")],
             "The rules were put aside, not ended. After the war most women did lose these jobs."),
            ("eu_nationalism", "causation",
             "Which statement best describes how the war affected the position of women in Britain?",
             "Many women gained the vote in 1918, though most lost their wartime jobs",
             [("Women kept their factory jobs, but none could vote until after 1945",
               "Women over 30 who met a property test could vote from 1918, and all women over 21 from 1928."),
              ("Women won equal pay by law in 1918 and kept it from then on",
               "Britain's Equal Pay Act was passed in 1970."),
              ("Women lost the vote that they had been given before the war",
               "They had not had the vote for Parliament before the war.")],
             "War work strengthened an old demand. The law of 1918 gave the vote to women over 30 who met a property test, and to nearly all men. "
             "In the factories the old order largely came back."),
        ],
    },
    {
        "id": "uncertain-atoms", "difficulty": "hard",                                    # 8.10
        "source": text(
            "The Ground Moves",
            "Physics in 1890 looked like a house that needed only a little more furniture. Newton's laws told where a planet or a billiard ball "
            "had been and where it would be. Then the walls moved. Max Planck in 1900 and Albert Einstein in 1905 found that energy came in small "
            "packets and that time itself ran differently for different observers. In 1927 Werner Heisenberg showed that the more exactly we know "
            "where an electron is, the less we can know about its motion. This was no fault in the instrument. Few people outside the "
            "universities could follow the mathematics, but many felt that the ground had gone. The new physics was not only a mood, though. In "
            "December 1938 two chemists in Berlin split the uranium atom. Less than seven years later a city was destroyed by it.",
            OURS),
        "questions": [
            ("eu_wwi", "source_analysis",
             "Which statement best expresses the author's argument about the new physics?",
             "It unsettled old certainties and also gave human beings a terrible new power",
             [("It proved that Newton's laws had been useless from the beginning",
               "Newton's laws still work for planets and billiard balls. They are no longer the whole story."),
              ("It mattered only to a few mathematicians and never touched ordinary life",
               "The last two sentences are about a city destroyed."),
              ("It restored people's faith in reason after the shock of the First World War",
               "The author says that \"many felt that the ground had gone.\"")],
             "The passage has two halves. The first is about doubt and the second, after \"though,\" is about the bomb."),
            ("eu_wwi", "causation",
             "How did ideas such as Heisenberg's affect thinking outside physics?",
             "They added to doubts that any knowledge could be fully objective",
             [("They led most governments to stop paying for scientific research",
               "Governments spent far more on science after 1927, above all in wartime."),
              ("They persuaded painters to go back to exact copies of nature",
               "Art of the time moved further from copying."),
              ("They convinced most people that history follows fixed laws",
               "Uncertainty in physics worked against that belief.")],
             "Writers and philosophers took the word \"uncertainty\" much further than the physicists did. It suited an age that had lost its "
             "confidence in progress."),
            ("eu_wwii", "causation",
             "Which circumstance best explains why much of the work on the atomic bomb was done by scientists born in Europe?",
             "Many of them had fled from fascist rule to Britain and America",
             [("The bomb was first built in Germany and then captured by the Allies",
               "The German project never came near to building a bomb."),
              ("American law did not allow its own citizens to work on weapons",
               "There was no such law, and many Americans worked on it."),
              ("The countries of Europe had agreed to build one together in 1939",
               "Europe was going to war in that year.")],
             "Racial laws drove out Einstein, Enrico Fermi, whose wife was Jewish, and many others. The Allies gained what the dictators threw "
             "away."),
        ],
    },
    {
        "id": "morgenthau-armenians", "difficulty": "hard",                               # 8.2
        "source": text(
            "The Orders for Deportation",
            "The Central Government now announced its intention of gathering the two million or more Armenians living in the several sections of "
            "the empire and transporting them to this desolate and inhospitable region [the Syrian desert]. ... They knew that the great majority "
            "would never reach their destination ... . When the Turkish authorities gave the orders for these deportations, they were merely "
            "giving the death warrant to a whole race; they understood this well, and, in their conversations with me, they made no particular "
            "attempt to conceal the fact.",
            "Henry Morgenthau, United States ambassador to the Ottoman Empire from 1913 to 1916, Ambassador Morgenthau's Story, 1918, on the "
            "events of 1915"),
        "questions": [
            ("eu_wwi", "source_analysis",
             "How should a historian weigh this book as evidence?",
             "He met the leaders himself, but wrote while his country was on the other side",
             [("He was never in the empire, so he could only repeat what refugees had told him",
               "He was the ambassador there, and he reports his own \"conversations.\""),
              ("He was an Ottoman official, so he would have tried to protect his government",
               "He represented the United States."),
              ("He wrote many years later, when nobody could check what he had said",
               "The book came out in 1918, three years after the events.")],
             "In 1918 the United States was at war with Germany, the empire's ally. Wartime books often served to win support, so the claims "
             "must be checked. Reports by diplomats of several countries, Germany among them, agree with him on the deportations and the killing."),
            ("eu_wwi", "causation",
             "How did the war help to bring about the events in the passage?",
             "Ottoman leaders saw the Armenians as a danger behind the Russian front",
             [("Russia had asked the sultan to move the Armenians away from the border",
               "Russia was the empire's enemy and claimed to protect its Christians."),
              ("The Allies had occupied the empire and ordered the deportations",
               "The empire was still fighting. Its own government gave the orders."),
              ("The empire had made peace and wanted to settle its soldiers in the desert",
               "Peace came only in 1918.")],
             "After defeats by Russia in the winter of 1914 to 1915, the government called the Armenians disloyal as a people. War gave it a reason "
             "to offer and hid what it was doing."),
            ("eu_wwi", "source_analysis",
             "Historians widely call these events a genocide. Which part of the passage bears most directly on that judgment?",
             "The orders were \"giving the death warrant to a whole race\"",
             [("The Armenians lived \"in the several sections of the empire\"",
               "This tells us where the people lived, not what was intended."),
              ("The government \"announced its intention\" in public",
               "An announcement of a move is not in itself a plan to destroy."),
              ("The region chosen was \"desolate and inhospitable\"",
               "Harsh land makes the deaths likely. The leaders' knowledge of the result matters more.")],
             "Genocide means the attempt to destroy a people as such, so the intention of those who gave the orders is the central question. About "
             "a million Armenians were killed or died. The Turkish government does not accept the term."),
        ],
    },
    {
        "id": "slump-table", "difficulty": "medium",                                      # 8.5
        "source": table(
            "Change from 1929 to 1932, in percent: industrial output, foreign trade and the number of people out of work. "
            "Source: Jerome Blum and others, The European World: A History, 1970.",
            ["", "Britain", "France", "Germany"],
            [["Output", "−23", "−24", "−41"],
             ["Trade", "−60", "−54", "−61"],
             ["Out of work", "+129", "+214", "+232"]]),
        "questions": [
            ("eu_wwi", "source_analysis",
             "Which statement does the table support?",
             "In all three countries trade shrank more than output",
             [("France had more people out of work in 1932 than Britain",
               "The table gives the change, not the number. France began with very few out of work."),
              ("Britain was the only one whose industry escaped the slump",
               "British output fell by nearly a quarter."),
              ("Germany's output fell most because its trade fell least",
               "Its trade fell by 61 percent, the largest fall of the three.")],
             "Trade fell by 54 to 61 percent and output by 23 to 41 percent. Tariffs and the lack of credit cut the links between countries."),
            ("eu_wwi", "causation",
             "Germany's industry fell further than that of Britain or France. What best explains the difference?",
             "German recovery had rested on American loans, which were called home",
             [("Germany had refused to trade with any other country since 1919",
               "Trade was large enough to fall by 61 percent."),
              ("Germany was the only one of the three that had fought in the war",
               "All three had fought from 1914 to 1918."),
              ("The peace treaty had forbidden Germany to have factories",
               "The treaty limited arms. Germany was still the strongest industrial country on the continent.")],
             "After the crash of 1929 American banks wanted their money back. German banks and firms had borrowed heavily, and many failed."),
            ("eu_wwi", "causation",
             "What did the economist John Maynard Keynes think that governments should do in such a slump?",
             "Borrow and spend, so that people had work and money to buy things",
             [("Cut wages and relief until the budget was in balance",
               "Many governments did this at first, and Keynes argued that it made things worse."),
              ("Wait, since falling prices would bring back full employment",
               "He thought that an economy could stay stuck for years."),
              ("Take over all factories and run them by a single plan",
               "That was the Soviet way. Keynes wanted to save capitalism, not to replace it.")],
             "When families and firms stop spending, he argued, the state can fill the gap. His ideas shaped policy in the West after 1945."),
        ],
    },
    {
        "id": "jackson-opening", "difficulty": "hard",                                    # 8.9, 8.11
        "source": text(
            "The Prosecutor Opens",
            "The wrongs which we seek to condemn and punish have been so calculated, so malignant, and so devastating, that civilization cannot "
            "tolerate their being ignored, because it cannot survive their being repeated. That four great nations, flushed with victory and "
            "stung with injury stay the hand of vengeance and voluntarily submit their captive enemies to the judgment of the law is one of the "
            "most significant tributes that Power has ever paid to reason. ... The common sense of mankind demands that law shall not stop with "
            "the punishment of petty crimes by little people. It must also reach men who possess themselves of great power ... .",
            "Robert H. Jackson, chief prosecutor for the United States, speech at the opening of the trial of Nazi leaders, Nuremberg, "
            "November 21, 1945"),
        "questions": [
            ("eu_wwii", "source_analysis",
             "Critics called the trial \"victors' justice.\" Which point in the passage is an answer to them?",
             "The victors could have taken revenge and chose to hold a trial",
             [("The victors had suffered no harm and could judge without anger",
               "He says that they were \"stung with injury.\""),
              ("The defendants were ordinary people who had only obeyed orders",
               "He says that they were not \"little people\" but men of \"great power.\""),
              ("The judges had been chosen from countries that had stayed out of the war",
               "They came from the four powers that had won.")],
             "To \"stay the hand of vengeance\" is to hold it back. Jackson admits that the judges are the winners and argues that law is still better "
             "than killing without a trial."),
            ("eu_wwii", "causation",
             "The prosecutors built their case mainly on the Germans' own papers and films. Why did this matter later?",
             "It left a record of the murder of Europe's Jews that was hard to deny",
             [("It showed that few Germans outside the government had been involved",
               "The records showed how many offices, firms and army units took part."),
              ("It allowed the four powers to agree on the borders of Germany",
               "Borders were a matter for diplomats, not for the court."),
              ("It proved that the Allies had known nothing of the camps before 1945",
               "The papers were about what Germans did. The Allies had received reports from 1942 on.")],
             "Minutes, orders and reports written by the killers themselves have been a main source for historians of the Holocaust ever since."),
            ("eu_wwii", "source_analysis",
             "Which idea that guided the trial broke most sharply with the older view of state sovereignty?",
             "Leaders can be punished for acts of state",
             [("A state may choose its own form of government",
               "This is part of the older view. It protects a state from outsiders."),
              ("A state that loses a war may have to give up land",
               "Losers had given up land for centuries."),
              ("Soldiers who surrender must be fed and kept from harm",
               "Treaties had said so since before the First World War.")],
             "Since 1648 rulers had claimed that no outsider could judge what they did at home. Nuremberg held persons responsible for crimes "
             "against peace and against humanity."),
        ],
    },
]

UNIT_9 = [
    {
        "id": "drina-towns", "difficulty": "hard",                                        # 9.5
        "source": table(
            "Bosniaks (called Muslims in 1991) in four districts of Bosnia and Herzegovina, as a percent of all residents. The borders of some "
            "districts changed after the war. Source: censuses.",
            ["District", "1991", "2013"],
            [["Višegrad", "64", "10"], ["Foča", "51", "7"], ["Zvornik", "59", "34"], ["Prijedor", "44", "32"]]),
        "questions": [
            ("eu_coldwar", "causation",
             "Which event best explains the change shown in the table?",
             "The killing and driving out of Bosniaks in the war of 1992 to 1995",
             [("The departure of Bosniaks for jobs in western Europe in the boom of the 1960s",
               "The census of 1991 was taken long after that boom, and the fall comes later."),
              ("A fall in the birth rate that halved the number of Bosniaks in the whole country",
               "In the country as a whole their share rose from about 43 to 50 percent."),
              ("The decision of most Bosniaks to call themselves Yugoslavs in the census of 2013",
               "Yugoslavia had broken up more than twenty years before.")],
             "These districts lay in land that Serb leaders wanted for a state of their own. An international court has convicted commanders of "
             "crimes against humanity there, and of genocide at Srebrenica in 1995."),
            ("eu_coldwar", "source_analysis",
             "What do the figures for Zvornik and Prijedor suggest, compared with those for Višegrad and Foča?",
             "Some of the people who had been driven out were able to return",
             [("The two districts had seen no fighting at all during the war",
               "Their shares fell too, by 25 and 12 points. Both saw killings and expulsions."),
              ("The two districts had never had many Bosniaks to begin with",
               "In 1991 Bosniaks were 59 and 44 percent of the residents."),
              ("The Serb population of the two districts had grown faster than elsewhere",
               "The table does not give Serb numbers, and faster growth would push the Bosniak share down.")],
             "The peace signed after talks at Dayton in 1995 gave refugees the right to go home. In some places many did, and in others hardly "
             "anyone."),
            ("eu_coldwar", "causation",
             "Most of eastern Europe left communism peacefully. What made war more likely in Yugoslavia?",
             "Leaders won support by stirring up national fears in a state of mixed peoples",
             [("Soviet troops marched in to keep the Yugoslav communists in power",
               "Yugoslavia had left the Soviet camp in 1948, and Moscow sent no troops."),
              ("NATO had planned to divide the country among its members",
               "NATO acted in Bosnia only late in the war."),
              ("Its peoples had lived apart, in regions that no one could leave, since 1945",
               "They lived side by side in many towns, and that was why drawing new borders was so violent.")],
             "As the communist party lost its hold, Slobodan Milošević in Serbia and nationalists in the other republics spoke of old wrongs. "
             "Millions of people lived outside the republic of their own nation."),
        ],
    },
    {
        "id": "the-troubles", "difficulty": "medium",                                     # 9.5
        "source": text(
            "Not About the Mass",
            "It is often called a war of religion. But nobody in Belfast was killed over the meaning of the Mass. The quarrel was about which "
            "state the six counties of Northern Ireland belonged to, and about who got the houses, the jobs and the votes in the meantime. "
            "Catholics marched for civil rights in 1968 and were met by police batons. British troops, sent in 1969 to keep the peace, were "
            "welcomed at first. Then, on January 30, 1972, soldiers fired on a march in Derry and killed thirteen unarmed people, and the Irish "
            "Republican Army had no trouble finding recruits. Loyalists had armed groups of their own. More than 3,500 people had died by the "
            "time of the agreement of 1998. It did not settle the question. It set out how to live with it.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What is the author's main claim about the conflict?",
             "It was about national loyalty and rights more than faith",
             [("It was caused by a dispute between churches over the Mass",
               "The author begins by rejecting this view."),
              ("It was planned by the British government to divide Ireland",
               "The author blames events on several sides and names no such plan."),
              ("It ended in 1998 because one side had won",
               "The agreement \"did not settle the question.\"")],
             "Religion marked who belonged to which side. The things they fought over were a border, houses, jobs and votes."),
            ("eu_coldwar", "causation",
             "What effect does the author say that the shootings of January 1972 had?",
             "They drove many Catholics to support armed struggle",
             [("They led the British army to leave Northern Ireland at once",
               "The army stayed for decades."),
              ("They persuaded both sides to lay down their weapons",
               "Most of the deaths came after 1972 began, not before."),
              ("They ended the civil rights movement by meeting all its demands",
               "The passage links them with new recruits for the IRA, not with reform.")],
             "Troops who had been welcomed as protectors now looked like an enemy. The IRA \"had no trouble finding recruits.\""),
            ("eu_coldwar", "source_analysis",
             "Which conflict in postwar Europe was most like this one?",
             "The campaign of the Basque group ETA, which killed in the hope of leaving Spain",
             [("The Hungarian rising of 1956, which was crushed by Soviet tanks",
               "That was a revolt of a whole country against the control of a foreign power."),
              ("The student revolt in Paris in May 1968, which grew into a general strike",
               "The students wanted a different society, not a different border."),
              ("The Berlin blockade, in which Stalin cut the roads to the western sectors",
               "This was a contest between the great powers of the Cold War.")],
             "In both cases a minority inside a west European state wanted to belong to another state or to have its own, and armed groups on its "
             "fringe killed for that aim for decades."),
        ],
    },
    {
        "id": "welfare-two-views", "difficulty": "medium",                                # 9.6
        "source": several("From Cradle to Grave", [
            text("Source 1",
                 "After 1948 a British miner could see a doctor, have a tooth pulled and be fitted for glasses without paying at the door. His "
                 "grandfather had hidden a bad lung for fear of the bill. William Beveridge had named five giants to be slain: want, disease, "
                 "ignorance, squalor and idleness. Governments of both parties went on with the fight for thirty years, and most of western Europe "
                 "did something like it. Taxes were high. But the people who paid them were the people who used the clinics.",
                 OURS),
            text("Source 2",
                 "The welfare states were built in good weather. In the 1950s and 1960s economies grew fast, workers were many and pensioners few. "
                 "After the oil crisis of 1973 growth slowed, prices and unemployment rose together, and people went on living longer. Promises made "
                 "for one age had to be paid for in another. Margaret Thatcher said so more loudly than most. Yet when she left office in 1990 the "
                 "health service was still there, because the voters would not hear of losing it.",
                 OURS),
        ]),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "On which point do the two authors agree?",
             "Public health care was popular with ordinary people",
             [("The taxes that paid for welfare were too high",
               "Source 1 says that taxes were high but defends them."),
              ("The welfare state had ended by 1990",
               "Source 2 says that the health service was still there."),
              ("Beveridge had promised more than any state could pay",
               "Only Source 2 speaks of promises that were hard to keep.")],
             "Source 1 describes people using the clinics that they paid for. Source 2 says that voters would not give the health service up."),
            ("eu_coldwar", "causation",
             "According to Source 2, why did the cost of welfare become a problem after 1973?",
             "Slower growth had to support more people in need",
             [("Governments had stopped collecting taxes from the rich",
               "Nothing is said of this."),
              ("Doctors and nurses had left for better pay in the United States",
               "The passage does not mention it."),
              ("Voters had lost interest in health care and pensions",
               "They cared so much that no government dared to end them.")],
             "The money came in more slowly just when more people needed it."),
            ("eu_wwii", "causation",
             "What best explains why so many countries built welfare states soon after 1945?",
             "The slump and the war had led people to expect security for everyone",
             [("The Marshall Plan required every country that took aid to offer free health care",
               "American aid came with no such condition, and Britain had begun its plans before it."),
              ("Overseas colonies paid for the whole cost of the new benefits",
               "Taxes and insurance payments at home paid for them, and empires were ending."),
              ("Churches and charities had asked the state to take over all their work",
               "The demand came from voters, unions and parties. Many charities went on working.")],
             "Mass unemployment in the 1930s and shared danger in the war made people feel that a state which could plan for war could also plan for "
             "peace."),
        ],
    },
    {
        "id": "mitterrand-turn", "difficulty": "hard",                                    # 9.6, 9.10
        "source": text(
            "The Turn of 1983",
            "François Mitterrand was elected president of France in May 1981 on a promise to break with capitalism, and for two years he seemed to "
            "mean it. The state took over banks and large companies. The minimum wage went up. Workers got a fifth week of paid vacation and a "
            "shorter working week, and could retire at sixty. The plan was that people with more money would buy more and put others back to work. "
            "They did buy more, and much of it came from abroad. Prices rose, unemployment did not fall, and the franc was devalued "
            "twice. In March 1983 it was in trouble again, and Mitterrand had to choose. He could leave the European system that tied the franc to its neighbors' currencies, "
            "or he could stay in it and cut spending. He stayed. The Socialists argued about it for a generation.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "How does the author explain the failure of the first plan?",
             "In an open economy much of the new spending went to goods made abroad",
             [("The higher minimum wage led French employers to move their factories abroad",
               "The passage does not say so. It tells what shoppers bought with the money."),
              ("The banks were returned to private owners before the plan could work",
               "The passage has the state taking the banks over, not giving them back."),
              ("The other states of Europe cut off all their trade with France",
               "Trade went on, and imports were the problem.")],
             "\"They did buy more, and much of it came from abroad.\" French spending created jobs in other countries."),
            ("eu_coldwar", "source_analysis",
             "What does Mitterrand's choice of 1983 best illustrate about European integration?",
             "Membership limited what a government could do with its own economy",
             [("Members gave up elections and let officials in Brussels choose their leaders",
               "French voters had chosen Mitterrand, and he made the choice himself."),
              ("Members were free to follow any policy as long as they traded with the others",
               "He had to choose between his policy and the currency system."),
              ("Members had to become socialist states before they could join",
               "Most of France's partners had governments of the center or the right.")],
             "To keep the franc in step with its neighbors, France had to keep its prices in step too. The euro later tied the members even more "
             "closely."),
            ("eu_coldwar", "causation",
             "The change of 1983 is best understood as part of which wider trend in the 1980s?",
             "Governments of the left and the right turned toward markets and tighter budgets",
             [("Western governments took the leading industries into public ownership",
               "That was the first plan, which France gave up. Others were selling such firms."),
              ("Western governments returned to high tariffs and closed their borders to goods",
               "The European Community was preparing a single market."),
              ("Western governments ended pensions and public health care altogether",
               "Spending was trimmed. The main programs remained.")],
             "Slow growth and inflation had weakened the postwar faith in public spending. Thatcher's Britain went furthest, but even a socialist "
             "president changed course."),
        ],
    },
    {
        "id": "women-commons", "difficulty": "easy",                                      # 9.8
        "source": table(
            "Women elected to the British House of Commons at four general elections. Source: official results.",
            ["Year", "Women", "All members"],
            [["1979", "19", "635"], ["1992", "60", "651"], ["1997", "120", "659"], ["2024", "263", "650"]]),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "Which statement does the table support?",
             "Women were still far from half of all members in 1997",
             [("Women made up more than half of all members in 2024",
               "Half of 650 is 325, and 263 is well below it."),
              ("The number of women fell between 1979 and 1992",
               "It rose from 19 to 60."),
              ("The House of Commons doubled in size between 1992 and 1997",
               "The number of women doubled. The House grew by eight seats.")],
             "In 1997 there were 120 women among 659 members, or about 18 percent."),
            ("eu_coldwar", "source_analysis",
             "In 1979 Margaret Thatcher became Britain's first woman prime minister. What does the table add to that fact?",
             "One woman could reach the top while very few sat in Parliament",
             [("Most voters in 1979 wanted a Parliament made up of women",
               "Only 19 of 635 members were women."),
              ("Women could not be elected to Parliament before 1979",
               "They could stand from 1918, and one was elected that year."),
              ("Thatcher's election at once brought many other women into the House",
               "There were still only 60 women in 1992, after she had left office.")],
             "A single famous career can hide how slowly things change for women in general. In 1979 about 3 members in 100 were women."),
            ("eu_coldwar", "causation",
             "Which step best explains the jump between 1992 and 1997?",
             "The Labour Party had some of its candidates chosen from lists of women only",
             [("Parliament passed a law that set aside half of all seats for women",
               "There was no such law, as the figure for 1997 shows."),
              ("Women over thirty were given the right to vote for the first time",
               "That happened in 1918."),
              ("The Conservative Party won again and doubled the number of its women",
               "Labour won in 1997, and 101 of the 120 women were Labour members.")],
             "Labour used the lists for a number of seats that it hoped to win. Parties in Scandinavia had used similar rules earlier."),
        ],
    },
    {
        "id": "atlantic-charter", "difficulty": "hard",                                   # 9.9
        "source": text(
            "Two Clauses of a Promise",
            "Second, they desire to see no territorial changes that do not accord with the freely expressed wishes of the peoples concerned;\n\n"
            "Third, they respect the right of all peoples to choose the form of government under which they will live; and they wish to see "
            "sovereign rights and self government restored to those who have been forcibly deprived of them.",
            "The Atlantic Charter, a joint statement by President Franklin D. Roosevelt and Prime Minister Winston Churchill, August 14, 1941"),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "In September 1941 Churchill told Parliament that the third clause was meant mainly for nations under Nazi rule. Why did he most "
             "likely say so?",
             "He feared that the peoples of the British Empire would claim the same right",
             [("He wanted to win Japan over by accepting its conquests in China",
               "The clause speaks against conquest, and Britain did not accept Japan's."),
              ("He wanted to tell Germany that Britain would make peace and leave Hitler in power",
               "The charter looks ahead to a world after Nazi rule, and Churchill refused to make peace with Hitler."),
              ("He wanted to give the countries of eastern Europe to the Soviet Union",
               "The clause speaks against changing borders without the people's consent.")],
             "\"All peoples\" could include Indians, Burmese and West Africans. Churchill wanted to defeat Hitler and to keep the empire."),
            ("eu_coldwar", "causation",
             "How did many nationalists in Asia and Africa use the charter?",
             "They turned its words against the powers that ruled them",
             [("They rejected it, because they did not want governments of their own",
               "A government of their own was just what they wanted."),
              ("They used it to ask that their countries be joined to the United States",
               "They asked for independence, not for a new ruler."),
              ("They ignored it, because news of it never reached the colonies",
               "Newspapers and student groups in the colonies took it up at once.")],
             "A promise made in public can be quoted. Leaders in India, Nigeria and elsewhere asked why a war for freedom in Europe should leave "
             "their own countries unfree."),
            ("eu_wwi", "source_analysis",
             "Which earlier statement had raised hopes of the same kind and disappointed them?",
             "Woodrow Wilson's call for national self-determination in 1918",
             [("The Balfour Declaration's promise about Palestine in 1917",
               "This was a promise to one people about one land."),
              ("The Berlin Conference's rules for claiming land in Africa in 1885",
               "That meeting raised no hopes in Africa. No Africans were invited."),
              ("The Congress of Vienna's restoration of old rulers in 1815",
               "The Congress was against the claims of nations.")],
             "In 1919 new states were made in Europe, but the colonies of the defeated powers were handed to the victors as mandates."),
        ],
    },
    {
        "id": "ways-out-of-empire", "difficulty": "medium",                               # 9.9
        "source": text(
            "Three Ways Out",
            "Sukarno declared Indonesia independent on August 17, 1945, two days after Japan gave up the war. The Dutch came back with soldiers all "
            "the same and fought for four years. They stopped when the United States, which was paying to rebuild the Netherlands, made it plain "
            "that the money could stop too. The French in Indochina had better luck with Washington, which by 1950 saw their war as part of the "
            "struggle against communism and paid for much of it. It did not save them. In 1954 they lost the valley of Dien Bien Phu, and "
            "Indochina with it. Two years later Britain and France landed at Suez to take back the canal, and the Americans and the Russians, who "
            "agreed on nothing else that autumn, told them to leave. In 1960 seventeen African states became independent in a single year.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What does the author show about the end of European empires?",
             "It depended on the superpowers as well as on Europe and its colonies",
             [("It happened because Europeans had planned it carefully since 1919",
               "The Dutch, French and British all fought to stay."),
              ("It was brought about by the United Nations against the will of Washington",
               "Washington's pressure is at the center of the story."),
              ("It took place only where colonial peoples had asked Moscow for troops",
               "No Soviet troops appear in the passage.")],
             "American money and pressure ended one war, prolonged another and stopped a third."),
            ("eu_coldwar", "causation",
             "Why did the United States treat the Dutch in Indonesia and the French in Indochina differently?",
             "In Indochina the independence movement was led by communists",
             [("In Indochina the French had promised to leave within a year",
               "The French fought on until 1954."),
              ("In Indonesia the Dutch had won the war by 1946",
               "They were still fighting in 1949."),
              ("In Indonesia the Americans hoped to found a colony of their own",
               "Nothing suggests this. The United States recognized the new state.")],
             "By 1950 the Cold War had reached Asia. Washington backed Sukarno, who had put down a communist rising in 1948, and helped France "
             "against Ho Chi Minh, who was a communist."),
            ("eu_coldwar", "causation",
             "What did the outcome at Suez in 1956 show about Britain and France?",
             "They could no longer act as great powers against the wishes of Washington",
             [("They had more influence in the Middle East than they had had before the war",
               "They were forced to withdraw, and their influence there fell sharply."),
              ("They had decided to join the Soviet Union against the United States",
               "Both stayed in NATO."),
              ("They had given up the last of their colonies before the crisis began",
               "Most of their African colonies became independent only after it.")],
             "American pressure on the British currency was enough to end the landing. In the next ten years both countries gave up nearly all of "
             "their African colonies."),
        ],
    },
    {
        "id": "creil-scarves", "difficulty": "hard",                                      # 9.11, 9.14
        "source": text(
            "Three Girls at Creil",
            "In September 1989 three girls at a middle school in Creil, north of Paris, were sent home for refusing to take off their headscarves in "
            "class. France talked of little else that autumn. To some teachers the case was simple: the public school had fought the Catholic "
            "Church for a century to become a place where no one's religion showed, and it was not going to begin again with another faith. Others "
            "saw three girls being kept from school in the name of freedom. What nobody could now pretend was that Muslims were guests in France. "
            "Their fathers had been recruited for its factories and building sites, but the girls had grown up there. In 2004 a law banned \"conspicuous\" "
            "signs of any religion in public schools, large crosses and skullcaps as well as scarves. It did not end the argument.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "The teachers' position in the third sentence rests on which French principle?",
             "The state and its schools must be neutral in matters of religion",
             [("The state must give each faith its own schools and pay for them",
               "The principle works the other way. Public schools belong to no faith."),
              ("The Catholic Church has a special place because most French people belong to it",
               "The school had \"fought the Catholic Church for a century.\""),
              ("Parents alone may decide what their children learn and wear",
               "The teachers put the rules of the school above the wishes of the family.")],
             "The French call it laïcité. A law of 1905 separated church and state, after a long struggle over who should control education."),
            ("eu_coldwar", "causation",
             "Which development had made such a case likely by 1989?",
             "Workers recruited in the boom years had stayed and raised families",
             [("France had conquered Algeria and offered its people free passage",
               "The conquest began in 1830, and Algeria had been independent since 1962."),
              ("The European Union had opened its borders to North Africa",
               "The free movement of people was for citizens of member states."),
              ("Most French Catholics had left the church for other religions",
               "Many had stopped going to church, but few had joined another faith.")],
             "In the 1950s and 1960s French industry needed labor, and much of it came from Algeria, Morocco and Tunisia. By the 1980s there was a "
             "generation born or brought up in France."),
            ("eu_coldwar", "source_analysis",
             "How did a party such as the National Front try to use disputes like this one?",
             "It presented immigrants as a threat to the nation's identity",
             [("It defended the right of all pupils to wear religious signs",
               "The party opposed immigration and what it called foreign customs."),
              ("It asked the state to recruit more workers from North Africa",
               "It wanted immigration stopped."),
              ("It said that religion had no importance in politics",
               "It made Islam one of its main subjects.")],
             "Jean-Marie Le Pen's party was founded in 1972 and began to win seats in the 1980s, when jobs were scarce. Similar parties grew in "
             "Austria and elsewhere."),
        ],
    },
    {
        "id": "test-tube-baby", "difficulty": "easy",                                     # 9.12
        "source": text(
            "A Birth in Oldham",
            "Louise Brown was born in a hospital in Oldham, in the north of England, on July 25, 1978. She weighed a little under six pounds, and "
            "newspapers around the world put her on the front page. Her parents had tried for nine years to have a child. Doctors had taken an egg "
            "from her mother, joined it with her father's sperm in a glass dish and put the tiny embryo back. Letters came by the sackful. Some were "
            "from couples who asked where to go. Others said that human life was no business of a laboratory, and the Catholic Church agreed with "
            "them. The British state took twelve years to decide what the law should be. Today millions of people owe their lives to the method, and "
            "the argument about what may be done with an embryo has never stopped.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What does the author want the reader to see about this new treatment?",
             "It gave hope to many and raised questions that remain open",
             [("It was a trick of the newspapers and had not really worked",
               "The child was born, and \"millions of people\" have followed."),
              ("It was accepted at once by the law and by all the churches",
               "The law took twelve years, and the Catholic Church objected."),
              ("It was so dangerous that it was soon given up",
               "It spread around the world.")],
             "The letters show both sides, and the last sentence says that the argument has \"never stopped.\""),
            ("eu_coldwar", "source_analysis",
             "The disagreement described here is most like the debate over which other development of the period?",
             "The legalizing of abortion in several countries",
             [("The building of tunnels and high-speed railways",
               "These raised questions of money and noise, not of when life begins."),
              ("The return of West Germany to the United Nations",
               "That was a matter of diplomacy."),
              ("The replacement of coal by oil and natural gas",
               "This was about cost, jobs and pollution.")],
             "In both cases medicine made something possible, and people who differed in religion and philosophy could not agree on whether it was right."),
            ("eu_coldwar", "causation",
             "Which broad change in European life does the passage illustrate best?",
             "Science gave people new choices and society new disputes",
             [("Governments left medicine entirely to doctors and patients",
               "The British state made a law about it."),
              ("Religion had disappeared from public debate by the 1970s",
               "The Catholic Church was one of the main voices in the argument."),
              ("People had lost all interest in having children",
               "Couples wrote to ask for the treatment.")],
             "The contraceptive pill, safer abortion, fertility treatment and later genetic testing all followed this pattern."),
        ],
    },
    {
        "id": "pill-and-pope", "difficulty": "medium",                                    # 9.12, 9.8
        "source": text(
            "Two Decisions about the Pill",
            "The contraceptive pill reached European drugstores in the early 1960s. In France it could not lawfully be sold as birth control. A law "
            "of 1920, passed to fill the cradles that the war had emptied, had made it a crime even to advertise such things. In December 1967 the "
            "parliament in Paris made the pill legal. Seven months later Pope Paul VI was asked by many Catholics to allow the pill too. A group of "
            "experts whom the popes had chosen had advised him to, but in July 1968 he refused. What happened next surprised the bishops. Millions of "
            "Catholic women in France, Italy and Spain went on going to church, and took the pill. In the same years the birth rate fell in all three "
            "countries, whatever the law or the pope said.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What does the author suggest about the influence of the Catholic Church in the 1960s and 1970s?",
             "Many people still belonged to it but made private decisions for themselves",
             [("Catholics left the church in a body on the day of the pope's decision",
               "They \"went on going to church.\""),
              ("Catholics obeyed the pope, so the pill was hardly used in Italy or Spain",
               "The author says that Catholic women there took it."),
              ("The church had lost interest in questions of family life",
               "The pope gave a firm ruling on just such a question.")],
             "The surprise lay in the word \"and\": women kept their faith and used the pill at the same time."),
            ("eu_coldwar", "causation",
             "The French law of 1920 was passed mainly because of which concern?",
             "The loss of life in the First World War and a low birth rate",
             [("The fear that women would take the jobs of soldiers coming home",
               "Many countries did push women out of jobs, but this law was about births."),
              ("The spread of a new pill that had not been tested",
               "The pill was invented some forty years later."),
              ("The wish to please the pope and end the quarrel with the church",
               "The aim was to have more children for the nation.")],
             "France had lost about 1.4 million soldiers, and its birth rate had been low for a century. Its leaders thought of population as strength."),
            ("eu_coldwar", "causation",
             "How did the pill most affect the lives of women in western Europe?",
             "They could plan births and stay longer in school or at work",
             [("They began to have larger families than their mothers had had",
               "Families became smaller."),
              ("They lost the right to divorce in most countries",
               "Divorce became easier in these years, in Italy from 1970."),
              ("They gave up paid work in order to look after more children",
               "More married women took paid work, not fewer.")],
             "Control over births was one of the changes that lay behind the women's movement of the 1970s."),
        ],
    },
    {
        "id": "greens-votes", "difficulty": "medium",                                     # 9.13
        "source": table(
            "The Greens in elections to the parliament of West Germany and, from 1990, of united Germany. Source: official results.",
            ["Year", "Votes (%)", "Seats"],
            [["1980", "1.5", "0"], ["1983", "5.6", "27"], ["1987", "8.3", "42"], ["1990", "5.1", "8"], ["1994", "7.3", "49"], ["1998", "6.7", "47"]]),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "Between 1980 and 1983 the Greens went from no seats to 27. What does the table suggest about the German election law?",
             "A party needed a certain share of the vote before it won any seats",
             [("The party with the most votes received all of the seats",
               "The Greens won seats with a small share of the vote."),
              ("Every party received a number of seats equal to its percentage",
               "In 1983 the Greens had 5.6 percent and 27 seats. The two numbers are not the same."),
              ("Seats were given only to parties that had been founded before 1980",
               "The Greens were a new party and won seats in 1983.")],
             "The line is drawn at 5 percent. The Greens passed it in 1983. In 1990 a special rule for the first election after reunification let a "
             "small number of members in."),
            ("eu_coldwar", "causation",
             "Which concern did most to bring voters to the Greens in the 1980s?",
             "Fear of nuclear power and nuclear weapons and of damage to nature",
             [("Anger at the ending of trade with the Soviet Union",
               "West Germany traded with the East throughout."),
              ("Hope of winning back the lands that Germany had lost in 1945",
               "That was a cause of the far right, and not of the Greens."),
              ("Demand for faster growth and more highways",
               "The Greens doubted that growth was always good.")],
             "New American missiles, dying forests and the accident at the Chernobyl reactor in 1986 all brought the party support."),
            ("eu_coldwar", "source_analysis",
             "Green parties later joined the criticism of globalization. Which argument was most typical of them?",
             "World trade without rules harms workers and uses up the earth",
             [("World trade should be freed from all rules on health and nature",
               "This is what they opposed."),
              ("Europe should seize colonies again to secure raw materials",
               "Greens were against empire."),
              ("Each country should make everything that it uses and end all foreign trade",
               "Greens often favored local goods, but they asked for fair rules and not for an end to trade.")],
             "They asked for sustainable development: an economy that does not live at the cost of poor countries or of later generations."),
        ],
    },
    {
        "id": "coca-cola-france", "difficulty": "easy",                                   # 9.13
        "source": text(
            "A Drink Goes to Paris",
            "When the Coca-Cola Company set out to bottle its drink in France in the late 1940s, it met an odd alliance. The Communists "
            "warned that the bottlers would be spies. Winegrowers feared for their sales. The finance ministry did not want profits to leave a poor "
            "country for a rich one. Behind these complaints lay a larger one. American money was rebuilding France, American films filled its "
            "theaters, and some people wondered what would be left that was French. The company won. Within a few years the young were drinking the "
            "stuff in cafés, under posters for American movies, and going home to listen to jazz. Their parents worried. They need not have. The French "
            "went on drinking wine, making films and complaining about America, often all in one evening.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What larger worry does the author see behind the complaints about Coca-Cola?",
             "That American culture would push French culture aside",
             [("That American soldiers would never leave French soil",
               "The passage is about drinks, films and money, not about troops."),
              ("That the Soviet Union would stop selling wine to France",
               "France made its own wine. The Soviet Union is not mentioned."),
              ("That French companies would lose their markets in Africa",
               "Nothing is said of Africa.")],
             "\"Some people wondered what would be left that was French.\""),
            ("eu_coldwar", "causation",
             "Why were French Communists especially hostile to the company?",
             "The Cold War had made them suspicious of American power",
             [("They were angry that France had been left out of the Marshall Plan",
               "France received a large share of that aid, and the Communists were against it."),
              ("They wanted France to join the war in Korea on the American side",
               "They opposed American policy."),
              ("They wanted the company to pay its French workers higher wages",
               "The passage speaks of spies and of American power, not of wages.")],
             "By 1948 Europe was divided. To the Communists the drink, like the Marshall Plan, was a way for the United States to take hold of France."),
            ("eu_coldwar", "source_analysis",
             "Which statement about globalization does the end of the passage support?",
             "People can take up foreign things and keep their own ways too",
             [("Foreign goods always destroy local customs within a few years",
               "The French \"went on drinking wine, making films.\""),
              ("Young people reject whatever comes from another country",
               "The young liked the American things best."),
              ("Governments can easily keep foreign culture out",
               "The ministry objected, and the company won.")],
             "The author's joke makes the point: wine, films and complaints about America \"all in one evening.\""),
        ],
    },
    {
        "id": "sixty-eight", "difficulty": "medium",                                      # 9.14
        "source": text(
            "May in Paris",
            "It began over small things: overcrowded lecture halls and rules about who might visit whose rooms at the new university in Nanterre. In "
            "the first days of May 1968 the police cleared students out of the Sorbonne, and by the end of the month millions of workers were on "
            "strike and there was no gasoline to be had. The students had grown up with refrigerators and full employment, and they were bored. Their "
            "walls said that it was forbidden to forbid. The strikers wanted something else. Higher pay "
            "brought most of them back to work in June, and at the end of the month voters gave General de Gaulle a landslide. So nothing had changed? "
            "In politics, not much. But in the "
            "next few years teachers, bosses, husbands and priests found that they were expected to explain themselves.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What does the author see as the lasting effect of May 1968?",
             "People became less willing to accept authority without a reason",
             [("France became a socialist republic with a new constitution",
               "\"In politics, not much\" had changed."),
              ("Workers and students formed a party that governed France",
               "Most workers went back to work, and de Gaulle's side won in June."),
              ("The universities returned to the strict rules of the past",
               "The author says that teachers were asked to explain themselves.")],
             "The last sentence names the change. It took place in schools, workplaces, homes and churches."),
            ("eu_coldwar", "source_analysis",
             "How did the aims of the strikers differ from those of the students, according to the author?",
             "The strikers wanted better pay, and the students a different life",
             [("The strikers wanted a revolution, and the students wanted better jobs",
               "Most strikers accepted a raise. The students had grown up with full employment."),
              ("The strikers wanted to run the universities, and the students wanted to run the factories",
               "The author says nothing like this about either group."),
              ("The strikers wanted to leave NATO, and the students wanted to stay in it",
               "NATO is not mentioned.")],
             "Most strikers went back with higher pay. They could not answer young people who found a comfortable life empty."),
            ("eu_coldwar", "causation",
             "Which development of the years after 1945 helps most to explain why there were so many restless students in 1968?",
             "The baby boom and prosperity had filled the universities",
             [("The hunger of the 1960s had driven young people to the cities",
               "The 1960s were years of plenty."),
              ("The army had been abolished, so young men had nothing to do",
               "France still had its army and military service."),
              ("The churches had taken control of higher education",
               "French universities were run by the state.")],
             "Many more children were born after the war, and many more families could afford to keep them in school. Buildings and teachers did not "
             "keep up."),
        ],
    },
    {
        "id": "vatican-council", "difficulty": "hard",                                    # 9.14
        "source": text(
            "The Old Man's Council",
            "Angelo Roncalli was seventy-six when he became Pope John XXIII, and the cardinals who chose him expected a quiet few years. Instead he "
            "called all the bishops of the world to Rome. Between 1962 and 1965 they voted that the Mass might be said in the languages that people "
            "spoke, that other Christians were separated brothers and not enemies, that no one should be forced in matters of faith, and that the Jews "
            "of today could not be blamed for the death of Jesus. The last point had been a long time coming. It was hard, after Auschwitz, to go on "
            "teaching as if words had no consequences. Some Catholics felt that the windows had been opened, and others that the roof had come off. The "
            "council had not asked whether Europe would go on coming to church. In the next thirty years a great part of it stopped.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "How does the author connect the council's statement on the Jews with recent history?",
             "The Holocaust had shown where hostile teaching could lead",
             [("Jewish leaders had threatened to break off relations with Italy",
               "The author gives a moral reason, not a threat."),
              ("Arab governments had asked for it as a step toward peace in the Middle East",
               "Several Arab governments objected to the statement. The passage does not mention them."),
              ("The Soviet Union had made such a statement the price of peace",
               "The Soviet Union does not appear in the passage.")],
             "\"It was hard, after Auschwitz, to go on teaching as if words had no consequences.\""),
            ("eu_reformation", "source_analysis",
             "How did this council differ most from the Council of Trent four centuries earlier?",
             "It looked for common ground with other Christians, as Trent had not",
             [("It was held without the pope, while Trent had been led by one in person",
               "John XXIII called it and Paul VI finished it."),
              ("It kept the Mass in Latin, while Trent had allowed the languages of the people",
               "This turns the two round."),
              ("It accepted the teaching of Luther, while Trent had left the question open",
               "Trent had condemned Luther's main ideas, and the later council did not adopt them.")],
             "Trent answered the Reformation by making Catholic teaching sharper. The council of the 1960s spoke of dialogue."),
            ("eu_coldwar", "source_analysis",
             "What does the end of the passage suggest?",
             "Church reform did not stop Europe from becoming more secular",
             [("The council caused most of the bishops to leave the church",
               "It was churchgoing among the people that fell."),
              ("Europeans went to church more often once they understood the Mass",
               "\"In the next thirty years a great part of it stopped.\" The Mass in their own language did not bring them back."),
              ("The council failed because John XXIII had not wanted any change",
               "He was the one who called it and wanted renewal.")],
             "The author does not blame the council. Prosperity, city life and the new freedoms of the 1960s were drawing people away in Protestant "
             "countries too."),
        ],
    },
    {
        "id": "sartre-lecture", "difficulty": "hard",                                     # 9.14
        "source": text(
            "No Excuses",
            "In October 1945 so many people pushed into a lecture hall in Paris that chairs were broken and several fainted. They had come to hear a "
            "philosopher. Jean-Paul Sartre told them that there is no God, no human nature and no plan, and that we make ourselves by what we do. It "
            "sounds bleak. Sartre said that it was the reverse, since a coward could stop being one. The crowd had just lived through four years of "
            "German occupation. They had seen neighbors hide a Jewish child and other neighbors write to the police. Most had done neither, and had "
            "told themselves that they had no choice. A philosophy that said there is always a choice, and no one to blame for it but yourself, was "
            "not an idea out of books. It was about last year.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What is the author's explanation for the appeal of existentialism in 1945?",
             "It spoke to people who had just faced hard choices",
             [("It gave people a scientific account of how history would end",
               "Sartre denied that there is any plan."),
              ("It promised that God would reward those who had resisted",
               "He told his audience that there is no God."),
              ("It let people forget the war by turning to beauty and pleasure",
               "\"It was about last year.\" It made them think about the war.")],
             "The author sets Sartre's claim beside what the audience had seen and done, and calls it \"not an idea out of books.\""),
            ("eu_coldwar", "source_analysis",
             "Which statement would an existentialist such as Sartre most likely have rejected?",
             "\"He acted badly, but his class and his upbringing left him no choice.\"",
             [("\"No one can tell you what your life is for. You have to decide it.\"",
               "This is close to the heart of his teaching."),
              ("\"By choosing for myself I show what I think a person ought to be.\"",
               "Sartre said something very like this."),
              ("\"To refuse to choose is also a choice, and I must answer for it.\"",
               "He held that we cannot escape freedom by doing nothing.")],
             "He taught that people hide behind such excuses. In his view we are always free enough to be responsible."),
            ("eu_coldwar", "causation",
             "Existentialism continued which earlier trend in European thought?",
             "The questioning of reason and progress that had begun before 1914",
             [("The confidence of the positivists that science would solve moral questions",
               "Existentialists doubted that science could tell anyone how to live."),
              ("The belief of the Enlightenment that all people share one unchanging nature",
               "Sartre denied that there is a fixed human nature."),
              ("The hope of the Romantics that nature would teach human beings what is good",
               "In his view nature gives us no lessons and no purpose.")],
             "Nietzsche had already asked how to live without old certainties. After the camps and the bomb the question was no longer only for "
             "philosophers."),
        ],
    },
]

SETS = {"apeuro": UNITS_1_TO_3 + UNITS_4_TO_6 + UNITS_7_AND_8 + UNIT_9}

# Lesson screens for topics that the lessons left out. An easy or medium lesson has room for three, a hard one for one,
# so the first screen of a skill is the one that every student sees.
SCREENS = {
    "eu_renaissance": [
        ("Four questions for any source",
         "On the exam nearly every multiple-choice question comes with a source. Read its credit line first. Who made it, when, for whom "
         "and why? A biased source is still useful: it shows what someone wanted others to believe.",
         ["Point of view: what did the author's job, faith or side make likely?",
          "Purpose: what did the author want readers to do?",
          "Audience: a private letter and a printed speech do not say the same things.",
          "Situation: what had just happened? The date in the credit line is a clue."]),
        ("Silver, sheep and serfs",
         "In the 1500s Europe's population grew and prices rose, grain fastest of all. People with goods to sell gained. People who lived on "
         "wages or fixed rents lost. The same grain market freed peasants in the west and tied them down in the east.",
         ["Causes of the price rise: more people to feed, and silver from America.",
          "England: landlords fenced in fields for sheep, and some villagers lost their land.",
          "East of the Elbe: lords who exported grain bound peasants to the soil.",
          "Trade moved from the Mediterranean to the Atlantic. Sugar was grown by enslaved Africans."]),
    ],
    "eu_reformation": [
        ("Art takes sides",
         "After 1517 a church's walls showed what its people believed. Calvinists took pictures out of their churches. Catholic leaders "
         "wanted more of them, clear enough to teach and strong enough to move. Two styles followed the calm of the Renaissance.",
         ["Mannerism (later 1500s): long, twisted bodies and unreal space. El Greco.",
          "Baroque (1600s): drama, light and great size. Rubens and Bernini.",
          "Who paid? Popes, kings and cities, to show their power.",
          "The Council of Trent (1563): religious art should teach the faith."]),
        ("Radicals and rebels",
         "Reform did not stop with Luther and Calvin. Anabaptists baptized adults, refused oaths and would not fight, so Catholics and "
         "Protestants both distrusted them. In the Netherlands religion, taxes and old rights together set off a revolt against Spain.",
         ["Anabaptists wanted a church of believers, apart from the state.",
          "The Dutch Revolt began in the 1560s. Spain accepted Dutch independence in 1648.",
          "Out of it came a republic that usually left other faiths in peace.",
          "France: civil wars from 1562 to 1598, ended by the Edict of Nantes."]),
    ],
    "eu_absolutism": [
        ("Making and trading before factories",
         "Long before factories, merchants took wool to village homes and paid families to spin and weave it. This putting-out system "
         "avoided the rules of town guilds. Meanwhile states tried to steer trade so that more gold came in than went out.",
         ["Putting-out, or cottage industry: work at home, paid by the piece.",
          "Mercantilism: sell more than you buy, protect home goods, control colonies.",
          "England's Navigation Acts (from 1651) shut Dutch ships out of its colonial trade.",
          "Adam Smith (1776) answered that such rules harm the people who buy."]),
        ("After 1648: interest before faith",
         "Religion mattered less in choosing allies after the Peace of Westphalia. When the Ottomans besieged Vienna in 1683, the "
         "Catholic king of France sent no help to the Catholic emperor. States joined together to stop any one of them from growing too strong.",
         ["1683: a Polish-led army saves Vienna. Austria then takes Hungary.",
          "Louis XIV's wars: coalitions form against him.",
          "Bigger armies need higher taxes and more officials.",
          "Poland's nobles could block both. Its neighbors divided it."]),
    ],
    "eu_enlightenment": [
        ("New goods, new rooms, new readers",
         "In the 1700s more people could buy tea, sugar, china and cotton. They met in coffeehouses, clubs and salons, and they read "
         "newspapers there. Ideas that had belonged to scholars became the talk of the town.",
         ["The Spectator (1711): three thousand copies a day, each read by many.",
          "Plague faded and food supply improved. Population grew.",
          "Cities grew by drawing people from the country, not by births.",
          "Neoclassical art, such as David's Horatii, praised duty to the state."]),
        ("Reason turned on the law",
         "Enlightenment writers asked of each old custom: does it work, and whom does it serve? Beccaria asked it of torture and found "
         "that it freed the strong and condemned the weak. Several rulers changed their laws and kept their power.",
         ["Beccaria, On Crimes and Punishments (1764): against torture.",
          "Prussia and Austria gave up judicial torture in the 1700s.",
          "Many such books came out without the author's name.",
          "Reform from above: the ruler changes the law, and no one elects the ruler."]),
    ],
    "eu_revolution": [
        ("The race for world trade",
         "In the 1600s the Dutch led Europe's trade with Asia. In the 1700s Britain and France fought for first place, in India, in America and "
         "at sea. Britain won, and a trading company became the ruler of Bengal.",
         ["Dutch East India Company: spices, taken and held by force.",
          "English company: Indian cotton cloth, then the taxes of Bengal (1765).",
          "Seven Years' War (1756–1763): France loses Canada and most of its power in India.",
          "The cost: new taxes in America, deeper debt in France."]),
        ("The heart answers back",
         "Not everyone thought that reason was enough. Methodist preachers moved crowds to tears. Poets and painters turned to feeling, "
         "nature and the past. We call their movement Romanticism.",
         ["John Wesley preached in the open air from 1739, to miners among others.",
          "Wordsworth: poetry is \"the spontaneous overflow of powerful feelings.\"",
          "Friedrich: one small figure before a vast nature.",
          "Interest in each people's own songs and past fed nationalism."]),
    ],
    "eu_industry": [
        ("Name the ideology",
         "New classes needed new ideas. To place a source, ask what it wants done with power. Should the state protect tradition, protect "
         "property, serve the workers or disappear?",
         ["Conservatives: trust tradition, king and church. Change slowly.",
          "Liberals: rights, constitutions and free trade. The state should do little.",
          "Marxists: workers should take over the state and the factories.",
          "Anarchists, such as Bakunin: no state at all, not even a workers' one."]),
        ("The age of steel and shopping",
         "From about 1870 steel, chemicals and electricity changed what Europe made. Railways and factories filled department stores with "
         "cheap goods. Late in the century many liberals came to think that the state must do more.",
         ["Department stores: fixed prices, low profit, quick sales.",
          "Shopping became a leisure activity for the middle class.",
          "Germany caught up with Britain and led in chemicals.",
          "Britain insured workers against sickness and unemployment in 1911."]),
    ],
    "eu_nationalism": [
        ("What the artists were doing",
         "Art changed with its time. To place a picture or a page, ask what the artist cares about most: a feeling, the facts of ordinary life, or "
         "the way that the eye sees.",
         ["Romanticism (to about 1850): emotion, nature, the past. Friedrich.",
          "Realism (from about 1848): workers, peasants, social problems. Millet, Dickens.",
          "Impressionism (1870s): light and the passing moment. Monet.",
          "After 1900: Cubism and abstract art. Art need not copy the world."]),
        ("Certainty, then doubt",
         "In the middle of the century many educated people expected science to explain everything. By 1900 that confidence was weaker. Biology, "
         "psychology and physics had all brought unsettling news.",
         ["Positivism (Comte): only facts tested by science count as knowledge.",
          "Darwin (1859): species change by natural selection.",
          "Social Darwinism misused him to defend war and empire.",
          "Nietzsche and Freud: people are not ruled by reason alone."]),
    ],
    "eu_wwi": [
        ("What the war broke",
         "In 1914 many Europeans still believed in progress. Machine guns, gas and four years in the trenches damaged that belief. The war also "
         "changed what women did, and the new physics made the world seem less certain.",
         ["Brooke (1914) praised a soldier's death. Owen (1917) called such praise a lie.",
          "Women made shells and ran services. In Britain many got the vote in 1918.",
          "Heisenberg (1927): some things in nature cannot be known exactly.",
          "1915: Ottoman leaders deported and killed about a million Armenians."]),
        ("When trade stopped",
         "After 1929 American loans were called home, and countries raised tariffs to protect their own producers. Trade fell by more than half in "
         "three years. Governments argued over whether to save or to spend.",
         ["Germany was hit hardest in Europe. Its recovery had rested on loans.",
          "Keynes: when others stop spending, the state should borrow and spend.",
          "Many governments cut wages and relief first.",
          "Voters without work turned to extreme parties."]),
    ],
    "eu_coldwar": [
        ("Life in the West after 1945",
         "Western states promised security from cradle to grave, and fast growth paid for it. After the oil crisis of 1973 growth slowed, and "
         "people began to argue about the cost. By then the workers invited from abroad had settled and raised families.",
         ["Welfare state: health care, pensions, help for the unemployed.",
          "The 1980s: Thatcher sold state firms. France changed course in 1983.",
          "Guest workers came from southern Europe, Turkey and North Africa.",
          "Later quarrels: religion in schools, and parties against immigration."]),
        ("Empires end, and old quarrels return",
         "Europe lost its colonies within about thirty years, sometimes by agreement and often after a war. Inside Europe, too, peoples "
         "fought over which state they should belong to.",
         ["Indonesia (1949), Indochina (1954), Algeria (1962): independence after war.",
          "Suez (1956): Britain and France must obey Washington.",
          "Northern Ireland: more than 3,500 dead before the agreement of 1998.",
          "Bosnia (1992–1995): \"ethnic cleansing,\" and genocide at Srebrenica."]),
        ("New voices, new arguments",
         "The generation born after the war questioned authority of every kind. Women asked for equal rights at work and at home. Science gave people "
         "new choices, and not everyone agreed that they were right.",
         ["1968: students and strikers shake France.",
          "The pill (1960s) and the first test-tube baby (1978).",
          "The Second Vatican Council (1962–1965) opens the Catholic Church to change.",
          "Greens: against nuclear power, for the environment. In parliament from 1983."]),
    ],
}
