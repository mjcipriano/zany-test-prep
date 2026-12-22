"""Source sets for AP European History (see history_sets.py for the format).

24 sets of three questions: 14 on a primary text, 4 on a short passage written for this app in a
historian's voice, 3 on data, 3 on a pair of texts. Every primary text was extracted from a Project
Gutenberg edition first published in 1930 or earlier, or is a work of the United States government;
the copies read and the claims checked are listed in docs/fact-checks/hist-eu.md. A cut is marked "..."
and an explanation added by us stands in square brackets.
"""
from __future__ import annotations

from .figures import bar_chart, line_graph
from .history_sets import figure, several, table, text

OURS = "Written for this app in the style of a modern historian"

SETS = [
    # ------------------------------------------------------------------ Unit 1
    {
        "id": "more-sheep", "difficulty": "easy",
        "source": text(
            "Sheep and People",
            "The increase of pasture ... by which your sheep, which are naturally mild, and easily kept in order, may be "
            "said now to devour men and unpeople, not only villages, but towns; for wherever it is found that the sheep of "
            "any soil yield a softer and richer wool than ordinary, there the nobility and gentry, and even those holy men, "
            "the abbots! not contented with the old rents which their farms yielded ... stop the course of agriculture, "
            "destroying houses and towns, reserving only the churches, and enclose grounds that they may lodge their sheep "
            "in them. ... One shepherd can look after a flock, which will stock an extent of ground that would require many "
            "hands if it were to be ploughed and reaped.",
            "Thomas More, Utopia, 1516, translated from the Latin by Gilbert Burnet, 1684. The speaker is an invented "
            "traveler describing England."),
        "questions": [
            ("eu_renaissance", "causation",
             "The change in land use that More's traveler describes was driven most directly by which development?",
             "Rising demand for wool from cloth makers in England and abroad",
             [("The crown's seizure of monastery lands under Henry VIII",
               "That began in the 1530s, twenty years after More wrote. Here the abbots are still landlords."),
              ("The arrival in English ports of cheap grain from America",
               "Cheap American grain reached Europe in quantity only in the nineteenth century."),
              ("Laws of Parliament that ordered landlords to fence in their fields",
               "Tudor laws tried, without much success, to stop the conversion of plowland to pasture.")],
             "Wool sold well, and sheep needed few hands, so landlords could earn more from pasture than from the rents of "
             "small farms. The passage points to the places with the \"softer and richer wool.\""),
            ("eu_renaissance", "source_analysis",
             "More gives this criticism to an invented traveler. What did he most likely gain by doing so?",
             "He could attack powerful landowners while keeping some distance from the attack",
             [("He could show that such abuses were found in the New World and not at home",
               "The traveler is speaking about England, not about the island of Utopia."),
              ("He could present the complaint as the finding of a royal inquiry",
               "The speaker is a private traveler. Nothing gives him the authority of the crown."),
              ("He could obey a rule that kept humanists from writing on public affairs",
               "There was no such rule. Many northern humanists wrote about law, war and government.")],
             "More was a lawyer who would soon serve the king. A speaker who was not himself let him say sharp things about "
             "nobles, gentry and abbots without saying them in his own name."),
            ("eu_renaissance", "causation",
             "Which later development in England carried the process described in the passage furthest?",
             "Acts of Parliament in the 1700s that divided common land among private owners",
             [("The Poor Law of 1601, which made each parish support its own poor",
               "The Poor Law dealt with some of the people who had lost a living. It did not enclose land."),
              ("The Corn Laws of 1815, which taxed imported grain so that landowners could sell at a high price",
               "Those laws favored the growing of grain. They did not turn common land into private fields."),
              ("The settlement of 1689, which gave Parliament control over taxes",
               "It strengthened Parliament, where landowners sat, but in itself it changed no one's fields.")],
             "Enclosure went on for centuries. From the middle of the eighteenth century it was usually done by a private act "
             "of Parliament, and thousands of such acts ended common rights over about a fifth of England."),
        ],
    },
    {
        "id": "vasari-properzia", "difficulty": "medium",
        "source": text(
            "A Sculptor of Bologna",
            "Properzia de' Rossi of Bologna, a young woman excellent not only in household matters, like the rest of them, "
            "but also in sciences without number, so that all the men, to say nothing of the women, were envious of her. ... "
            "This [her success at small carvings] encouraged her, since there were decorations to be made for the three "
            "doors of the first facade of S. Petronio all in figures of marble, to ask the Wardens of Works, by means of her "
            "husband, for a part of that work; at which they were quite content, on the condition that she should let them "
            "see some work in marble executed by her own hand. ... Maestro Amico, who out of envy always dissuaded her ... went so far with his malignity, ever "
            "speaking ill of her to the Wardens, that she was paid a most beggarly price for her work.",
            "Giorgio Vasari, Lives of the Most Eminent Painters, Sculptors and Architects, Florence, 1550 and 1568, "
            "translated from the Italian by Gaston du C. de Vere, 1913"),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "Vasari's admiration for de' Rossi most clearly reflects which idea of the Italian Renaissance?",
             "A gifted person should win fame by excelling at many pursuits",
             [("An artist should stay unnamed so that the work honors God alone",
               "That is closer to medieval practice. Vasari wrote a whole book to make artists famous by name."),
              ("Women and men should receive the same schooling and enter the same trades",
               "Vasari treats her as a marvel, an exception. He does not ask for equal training."),
              ("An artist's first duty is to serve the prince who pays for the work",
               "Princes did pay for art, but no prince appears here, and her own talent is what he praises.")],
             "The praise of a person skilled in household matters, in \"sciences without number\" and in marble is the ideal "
             "of the many-sided individual, and fame is the proper reward for it."),
            ("eu_renaissance", "source_analysis",
             "Which detail in Vasari's account best shows a limit on de' Rossi that a man of equal skill would not have met?",
             "She approached the Wardens \"by means of her husband\"",
             [("She had to show work \"executed by her own hand\"",
               "She was known only for small carvings. A man who had shown no work in marble could have been asked the same."),
              ("The decorations were to be \"all in figures of marble\"",
               "That describes the commission and applied to every sculptor who worked on it."),
              ("She was thought excellent in \"household matters, like the rest of them\"",
               "This shows what was expected of women, but Vasari offers it as praise and it barred her from nothing.")],
             "The proposal was hers, and so was the skill, yet the request went through her husband. That shows that a "
             "woman was expected to do business through a man."),
            ("eu_renaissance", "source_analysis",
             "The part played by the Wardens of Works is best understood in the context of which feature of Italian city life?",
             "Churches and civic bodies hired artists by contract and used buildings to compete for prestige",
             [("Artists made finished pieces for open markets and sold them to whoever came by",
               "That fits the Dutch towns of the seventeenth century better. Here the work is commissioned for one building."),
              ("Royal academies set the rules of style and shared out the public commissions among their members",
               "Royal academies of this kind belong to France in the seventeenth century, not to Bologna in the 1520s."),
              ("The Inquisition examined each design before a sculptor could be paid",
               "The Wardens looked at skill and price. No religious court takes part in the account.")],
             "A board in charge of a church's building fund handed out the work, asked for proof of skill and set the price. "
             "Such boards, guilds and town councils were among the great patrons of the Renaissance."),
        ],
    },
    {
        "id": "bread-and-silver", "difficulty": "hard",
        "source": text(
            "Bread, Silver and Serfs",
            "Between about 1520 and 1640 the price of bread in much of Europe rose several times over, and people wanted to "
            "know why. In 1568 the French jurist Jean Bodin pointed to American silver. He was partly right. But prices had "
            "begun to climb before the great shipments from Peru, and they climbed fastest for grain, less for cloth or "
            "nails. That pattern suggests that mouths were multiplying faster than harvests. More interesting than the cause "
            "is the question of who gained. An English farmer with a long lease at an old rent sold dear and paid cheap. A "
            "Castilian gentleman living on fixed dues watched his income shrink. East of the Elbe River, lords who shipped "
            "rye to Amsterdam did not raise wages to get more of it to the port. They tied their peasants to the soil. One "
            "market, served by the same ships, loosened one society and locked up another.",
            OURS),
        "questions": [
            ("eu_renaissance", "source_analysis",
             "Which finding would most weaken the author's own explanation of the rise in grain prices?",
             "Grain harvests in most regions had grown faster than the number of people",
             [("Silver landed at Seville increased sharply in the years after 1560",
               "The author already grants that silver played a part. This would not touch the claim about population."),
              ("Most towns of western Europe gained inhabitants in the sixteenth century",
               "That would support the author, since more mouths in the towns meant more demand for bread."),
              ("Many townspeople of the time blamed the price of bread on merchants who hoarded grain",
               "What people believed does not show what was in fact happening to harvests and to the number of mouths.")],
             "The author argues that \"mouths were multiplying faster than harvests.\" If harvests had in fact outrun "
             "population, that explanation would fail, whatever silver had done."),
            ("eu_renaissance", "causation",
             "Which difference best explains why the same grain market had opposite effects in England and east of the Elbe?",
             "Eastern nobles faced weak towns and rulers who needed their support, so they could bind their peasants",
             [("Eastern peasants had never been free, while English serfs had been released by a royal decree",
               "Many eastern peasants had been free or nearly so before about 1500, and no decree ended serfdom in England."),
              ("Eastern estates grew grain only for their own use and had no reason to pay for labor",
               "The passage says the opposite: the lords were shipping rye to Amsterdam."),
              ("English landlords had turned nearly all their fields into sheep pasture and no longer needed farm workers",
               "Enclosure for sheep changed some districts, but the English farmer in the passage still \"sold dear.\"")],
             "In Poland, Prussia and Hungary the nobles won wide powers over the peasants from rulers who relied on them, and "
             "declining towns offered few places to run to. Historians call the result the second serfdom."),
            ("eu_absolutism", "causation",
             "Which state of the 1600s built much of its wealth on the trade in grain that the passage describes?",
             "The Dutch Republic, whose ships carried Baltic rye to buyers across western Europe",
             [("Venice, whose merchants supplied the cities of the eastern Mediterranean with Polish grain",
               "Venice had grown rich on the trade of the Mediterranean and the Levant, not on that of the Baltic."),
              ("Portugal, whose traders exchanged Asian pepper at Danzig for the rye that they sold in France",
               "Portuguese wealth came from the Indian Ocean and Brazil. Others carried the Baltic trade."),
              ("Spain, whose fleets took American silver to the Baltic and brought grain back for sale",
               "The treasure fleets sailed to Seville. Silver did reach the Baltic, but Spain did not carry that trade.")],
             "Dutch merchants called the Baltic trade the mother trade. Rye bought at Danzig and other ports was stored in "
             "Amsterdam and sold on, which helped to pay for the Republic's rise."),
        ],
    },
    # ------------------------------------------------------------------ Unit 2
    {
        "id": "luther-teresa", "difficulty": "hard",
        "source": several("Two Voices on Authority", [
            text("Source 1",
                 "[A]n ordinary man may have true understanding; why then should we not follow him? Has not the pope erred "
                 "many times? ... Therefore it is a wickedly invented fable, and they cannot produce a letter in defence of "
                 "it, that the interpretation of Scripture or the confirmation of its interpretation belongs to the pope "
                 "alone.",
                 "Martin Luther, An Open Letter to the Christian Nobility of the German Nation, 1520, translated by C. M. "
                 "Jacobs, 1915"),
            text("Source 2",
                 "I look upon it as a most certain truth, that the devil will never deceive, and that God will not suffer him "
                 "to deceive, the soul which has no confidence whatever in itself; which is strong in faith, and resolved to "
                 "undergo a thousand deaths for any one article of the creed; which ... always labours ... to mould itself "
                 "on the teaching of the Church ... . No imaginable revelations, not even if it saw the heavens open, could "
                 "make that soul swerve in any degree from the doctrine of the Church.",
                 "Teresa of Ávila, a Spanish nun who reported visions, in her Life, written in the 1560s for her confessors, "
                 "translated by David Lewis, 1870"),
        ]),
        "questions": [
            ("eu_reformation", "source_analysis",
             "On which question do these two passages disagree most sharply?",
             "Whether a believer's own judgment may stand against the teaching of the church",
             [("Whether God ever gives true understanding to people who are not priests",
               "Both allow it. Luther speaks of an ordinary man, and Teresa, a nun, reported visions of her own."),
              ("Whether a sincere Christian can be deceived in matters of religion",
               "Both accept that people err. Luther says it of popes, and Teresa fears being misled herself."),
              ("Whether faith matters to salvation as well as good works",
               "Neither passage argues this point, and Teresa praises a soul that is \"strong in faith.\"")],
             "Luther would follow an ordinary man who understands Scripture better than the pope. Teresa says that even a "
             "vision of heaven should not move the soul from \"the doctrine of the Church.\""),
            ("eu_reformation", "source_analysis",
             "Teresa wrote while the Spanish Inquisition was hunting for heresy. How does this most likely bear on Source 2?",
             "It gave a woman who claimed visions a strong reason to stress her obedience",
             [("It explains why she ranks her own visions above what her confessors taught",
               "She does the reverse. No revelation could make the soul leave the church's doctrine."),
              ("It shows that she privately agreed with Luther and hid the fact",
               "Caution does not prove a secret belief, and nothing in her writings supports this one."),
              ("It means that the passage was dictated by the Inquisitors and cannot tell us anything about her",
               "She wrote it herself. Pressure shapes a source, but it does not make the source useless.")],
             "People who claimed direct messages from God were suspect, women above all, and her Life was in fact examined by "
             "the Inquisition. That does not make her insincere, but it helps to explain the emphasis."),
            ("eu_reformation", "causation",
             "Luther's argument in Source 1 did most to bring about which later difficulty among Protestants?",
             "They split into rival churches that read the same Bible in different ways",
             [("They lost the use of the Bible in the languages that people spoke",
               "Protestants spread such translations. Luther's own German Bible is the best known."),
              ("They had to accept the emperor's right to settle questions of doctrine",
               "The Lutheran princes resisted Charles V, and the Peace of Augsburg left the choice to each prince."),
              ("They were left without educated ministers, since preaching was open to anyone who wished to try it",
               "Lutheran and Calvinist churches trained their ministers with care, at Wittenberg and Geneva among others.")],
             "If no single authority may settle the meaning of Scripture, disagreements have no final judge. Lutherans, "
             "Zwinglians, Calvinists and Anabaptists soon parted over the sacraments, baptism and the state."),
        ],
    },
    {
        "id": "veronese-inquisition", "difficulty": "medium",
        "source": text(
            "A Painter Is Questioned",
            "Q. Did some person order you to paint Germans, buffoons, and other similar figures in this picture?\n\n"
            "A. No, but I was commissioned to adorn it as I thought proper; now it is very large and can contain many "
            "figures. ...\n\n"
            "Q. Does it seem suitable to you, in the Last Supper of our Lord, to represent buffoons, drunken Germans, dwarfs, "
            "and other such absurdities?\n\n"
            "A. Certainly not. ...\n\n"
            "Q. Do you not know that in Germany and other countries infested by heresy, it is habitual, by means of pictures "
            "full of absurdities, to vilify and turn to ridicule the things of the Holy Catholic Church, in order to teach "
            "false doctrine to ignorant people who have no common sense?",
            "Questioning of the painter Paolo Veronese by the Holy Office (the Inquisition), Venice, 1573, translated by F. "
            "Marion Crawford in Salve Venetia, 1905"),
        "questions": [
            ("eu_reformation", "source_analysis",
             "The questioners' worry about Veronese's picture is best understood in the context of which development?",
             "The Council of Trent's demand for religious art that taught the faith clearly",
             [("The spread of image breaking in Venice, where crowds had emptied the churches of pictures",
               "Image breaking happened in Protestant areas such as parts of the Low Countries, not in Catholic Venice."),
              ("The Venetian guilds' rule that a painter follow the contract to the letter",
               "The questions concern religion, and Veronese says that the choice of figures was left to him."),
              ("The papacy's decision to ban the painting of scenes from the Gospels",
               "Rome wanted such scenes painted, and painted properly. It never banned them.")],
             "The council's decree on images of 1563 stressed that pictures should instruct believers. Ten years later the "
             "judges in Venice feared that jesters and drunkards at the Last Supper would teach the wrong lesson."),
            ("eu_reformation", "source_analysis",
             "What do Veronese's answers suggest about how he understood his work on this picture?",
             "He thought a painter was free to fill out a scene as the picture required",
             [("He thought a picture should show what the Gospel says and nothing more",
               "Then he would not have added jesters and dwarfs that the Gospel never mentions."),
              ("He thought that each figure should be chosen by the patron who paid",
               "He says no one ordered the extra figures and that he was to adorn it \"as I thought proper.\""),
              ("He thought of the Germans as a joke against Lutheran belief that Catholics would enjoy",
               "He offers no such defense. He speaks of the size of the picture and the space to be filled.")],
             "He was asked to adorn a \"very large\" canvas, and he added figures because there was room for them. That is an "
             "artist's reason, not a theologian's."),
            ("eu_reformation", "causation",
             "Ordered to correct the picture, Veronese kept the figures and renamed it The Feast in the House of Levi. This "
             "outcome best supports which conclusion?",
             "The Inquisition could call artists to account, but its hold over them had limits",
             [("The Inquisition had power over priests and monks but none over laypeople",
               "Veronese was a layman, and he was summoned, questioned and ordered to make changes."),
              ("The painters of Venice had by then given up religious subjects for portraits",
               "He went on painting for churches, and the renamed picture still shows Christ at table."),
              ("The rulers of Venice had closed the Inquisition's court in the city before the case was settled",
               "The court went on sitting in Venice until 1797, with laymen named by the state beside the clergy.")],
             "The judges could frighten a painter, but a new title satisfied them and the jesters stayed. Catholic reform "
             "shaped art through pressure and bargaining as well as through rules."),
        ],
    },
    {
        "id": "scot-witches", "difficulty": "medium",
        "source": text(
            "Who Is Called a Witch",
            "One sort of such as are said to bee witches, are women which be commonly old, lame, bleare-eied, pale, fowle, "
            "and full of wrinkles ... . These go from house to house, and from doore to doore for a pot full of milke, yest "
            "[yeast], drinke, pottage [soup], or some such releefe; without the which they could hardlie live ... . "
            "Doubtlesse (at length) some of hir neighbors die, or fall sicke; or some of their children are visited with "
            "diseases that vex them strangelie ... . Which by ignorant parents are supposed to be the vengeance of witches. "
            "Yea and their opinions and conceits are confirmed and maintained by unskilfull physicians.",
            "Reginald Scot, an English country gentleman, The Discoverie of Witchcraft, 1584 (original spelling)"),
        "questions": [
            ("eu_reformation", "source_analysis",
             "Scot most likely described the accused women in this way in order to",
             "persuade readers that poverty and fear, not magic, lay behind the charges",
             [("warn households to turn beggars away before they could do harm",
               "He blames ignorant parents and poor doctors for the belief, not the women for the sickness."),
              ("show that the women had real powers but used them only when in need",
               "He calls the idea of a witch's vengeance the opinion of the ignorant."),
              ("press the magistrates to put unskillful physicians on trial in place of old women",
               "He criticizes the physicians for backing up a false belief, but he does not call for trials.")],
             "Scot gives each step a natural explanation: a poor woman begs, someone later falls ill, and frightened "
             "neighbors join the two. His book set out to stop such prosecutions."),
            ("eu_reformation", "causation",
             "Which change in village life of the later 1500s best helps to explain the tensions that Scot describes?",
             "Population and prices rose, leaving more poor people to ask their neighbors for help",
             [("Wages rose faster than prices, so that few villagers would still give to beggars",
               "Wages lagged behind prices in this period, and poverty grew."),
              ("Village churches closed, so that sickness no longer had a religious meaning for most people",
               "The churches stayed open, and most people still saw God or the Devil behind misfortune."),
              ("Trained doctors settled in most villages and taught that disease had natural causes",
               "Few villages had a trained doctor, and Scot says that the unskilled ones encouraged the belief.")],
             "Bread cost more and more people begged. Some historians argue that neighbors who had refused "
             "help and then met with bad luck were ready to suspect the person they had turned away."),
            ("eu_enlightenment", "causation",
             "Which development did most to end witch trials in much of western Europe by about 1700?",
             "Judges came to doubt that the crime could be proved and restricted the use of torture",
             [("Rulers handed the trials to village assemblies, which were slower to convict",
               "Local courts were often the harshest. Trials fell where higher courts took control."),
              ("Catholic and Protestant leaders agreed in public that the Devil did not exist",
               "Neither side said so. Many doubters still believed in the Devil but not in the evidence."),
              ("Poor relief had by then done away with begging in the countryside",
               "Rural poverty was still widespread in 1700 and long after.")],
             "Educated judges grew uneasy with confessions gained by torture and with convictions that could not be checked. "
             "The demand for evidence, close to that of the new science, did more than any change in popular belief."),
        ],
    },
    # ------------------------------------------------------------------ Unit 3
    {
        "id": "saint-simon-court", "difficulty": "easy",
        "source": text(
            "The King Notices",
            "He was exceedingly jealous of the attention paid him. Not only did he notice the presence of the most "
            "distinguished courtiers, but those of inferior degree also. ... He marked well all absentees from the Court, "
            "found out the reason of their absence, and never lost an opportunity of acting towards them as the occasion "
            "might seem to justify. With some of the courtiers (the most distinguished), it was a demerit not to make the "
            "Court their ordinary abode; with others 'twas a fault to come but rarely; for those who never or scarcely ever "
            "came it was certain disgrace. When their names were in any way mentioned, \"I do not know them,\" the King would "
            "reply haughtily.",
            "The Duke of Saint-Simon, Memoirs, on Louis XIV and the court at Versailles, written after the king's death, "
            "translated from the French by Bayle St. John, 1857"),
        "questions": [
            ("eu_absolutism", "causation",
             "What larger aim did Louis XIV serve by treating absent nobles in the way Saint-Simon describes?",
             "Keeping the great nobles close to him and dependent on his favor",
             [("Preparing the great nobles to rule their provinces without royal officials",
               "He wanted the opposite. Royal officials called intendants did much of the work in the provinces."),
              ("Raising money by charging the nobles rent for their rooms",
               "Rooms at Versailles were a favor that the king granted, not a source of income."),
              ("Persuading the nobles to settle in Paris and take up trade",
               "He wanted them at court. Nobles who engaged in most kinds of trade risked their status.")],
             "A noble who lived at court, waiting for a word or a pension, was not raising an army at home. After the Fronde "
             "revolts of his childhood, Louis had reason to want the great families where he could see them."),
            ("eu_absolutism", "source_analysis",
             "Saint-Simon was a duke who cared deeply about the rank of his class. How should this affect a reader's use of "
             "his account?",
             "He may paint the king harshly out of anger at lost noble power",
             [("He must have praised the king's methods, since a royal censor read each page",
               "The memoirs were private and were written after the king had died. The tone is not one of praise."),
              ("He can only be repeating rumors, since dukes were kept away from court",
               "He lived at court for years, and dukes were the very people the king wanted there."),
              ("He is likely to be neutral, since a duke had nothing to gain or lose from royal favor",
               "Dukes had a great deal to gain and lose, as the passage itself shows.")],
             "He knew the court from the inside, which makes him valuable. He also thought that the king had humbled the old "
             "nobility, and a careful reader allows for the grudge."),
            ("eu_absolutism", "source_analysis",
             "How did the position of the English nobility after 1689 differ most from that of the courtiers in the passage?",
             "Through Parliament they shared in making laws and granting taxes",
             [("They paid no taxes at all, while the French nobility paid the heaviest ones",
               "English landowners paid the land tax. It was the French nobles who were spared the main direct tax."),
              ("They were shut out of the royal court and could serve only as army officers",
               "English nobles went to court and also held the chief offices of state."),
              ("They had lost their titles and lands in the settlement that followed the Glorious Revolution",
               "The settlement protected property. The nobles were among its chief supporters.")],
             "The Bill of Rights required the consent of Parliament for laws and taxes. Nobles sat in the House of Lords and "
             "influenced elections to the Commons, so their power did not hang on the king's glance."),
        ],
    },
    {
        "id": "dutch-pictures", "difficulty": "medium",
        "source": text(
            "Pictures for Cobblers",
            "An English traveler who passed through the Dutch Republic in 1640 noted with surprise that blacksmiths and "
            "cobblers often owned pictures. In his own country paintings belonged to great houses. In a town such as Haarlem "
            "or Delft a small landscape might cost no more than a tradesman could spare after a good year. The painters "
            "adjusted. With no bishops to order altarpieces and no king with a gallery to fill, they turned out what sold: "
            "cows in evening light, a woman reading a letter by a window, a lemon half peeled. Each kept to his line, as a "
            "baker keeps to bread. It would be a mistake to call these men free. The buyer had taken the place of the "
            "patron, and buyers were many, thrifty and quick to change their minds. Several of the painters we now admire "
            "most died poor.",
            OURS),
        "questions": [
            ("eu_absolutism", "causation",
             "The market for pictures that the passage describes depended most on which feature of the Dutch Republic?",
             "Wealth from trade that reached a broad middle class in the towns",
             [("A royal academy that trained painters and set the prices of their work",
               "The Republic had no king. An academy of that kind was founded in France."),
              ("Large estates whose noble owners filled their country houses with art",
               "The passage says that the buyers were tradesmen and that there were few great patrons."),
              ("A Catholic revival that rebuilt and decorated the churches of its towns",
               "The public church was Calvinist and kept its buildings plain, so painters got few orders from it.")],
             "Shipping, finance and industry brought money to merchants, shopkeepers and craftsmen, who had homes to "
             "furnish. That broad demand supported painters who worked for no one in particular."),
            ("eu_absolutism", "source_analysis",
             "Which statement best expresses the author's main argument about Dutch painters?",
             "They exchanged dependence on patrons for dependence on a market",
             [("They won a freedom that painters elsewhere in Europe would not have for two centuries",
               "The author warns against this reading: \"It would be a mistake to call these men free.\""),
              ("They failed as a group because tradesmen would not pay for good work",
               "Several died poor, but the passage describes a busy market with many buyers."),
              ("They chose humble subjects as a way to criticize the rich and the idle",
               "The passage gives a different reason. Such subjects were \"what sold.\"")],
             "The passage first shows how the lack of bishops and kings changed what was painted, and then insists that the "
             "buyer \"had taken the place of the patron.\""),
            ("eu_absolutism", "source_analysis",
             "Compared with the Dutch art in the passage, painting at the court of Louis XIV was more often meant to",
             "glorify the ruler through grand scenes from history and myth",
             [("please artisans with cheap pictures of their own trades",
               "That is closer to the Dutch market. The French court bought for palaces."),
              ("record the daily life of middle-class families",
               "Homes and streets were Dutch specialties. The court preferred what was noble and heroic."),
              ("decorate Calvinist churches with scenes from the Bible",
               "Calvinists kept pictures out of their churches, and Louis XIV was a Catholic who persecuted them.")],
             "Le Brun painted the king's victories on the ceiling of the Hall of Mirrors at Versailles. Art there served "
             "the monarchy. Dutch art served private homes."),
        ],
    },
    # ------------------------------------------------------------------ Unit 4
    {
        "id": "galileo-messenger", "difficulty": "medium",
        "source": text(
            "Four New Stars",
            "And so, inasmuch as under your patronage, most serene Cosmo, I have discovered these stars, which were unknown to all astronomers "
            "before me, I have, with very good right, determined to designate them with the most august name of your "
            "family. ...\n\n"
            "[W]e have a notable and splendid argument to remove the scruples of those who can tolerate the revolution of "
            "the planets round the Sun in the Copernican system, yet are so disturbed by the motion of one Moon about the "
            "Earth ... that they consider that this theory of the constitution of the universe must be upset as impossible; "
            "for now ... our sense of sight presents to us four satellites circling about Jupiter, like the Moon about the "
            "Earth, while the whole system travels over a mighty orbit about the Sun in the space of twelve years.",
            "Galileo Galilei, The Sidereal Messenger, Venice, 1610: from the dedication to Cosimo de' Medici, Grand Duke of "
            "Tuscany, and from the closing pages. Translated by Edward Stafford Carlos, 1880"),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "What was Galileo's most likely purpose in naming the satellites after the Medici family?",
             "To gain the support of a rich court for himself and his work",
             [("To give credit to Cosimo, who had seen them first through his own telescope",
               "Galileo says that they were unknown to all astronomers \"before me.\""),
              ("To hide a discovery that the family had paid him to keep secret",
               "He was publishing it in a printed book, for anyone to read."),
              ("To announce that he rejected the authority of the pope over science and religion",
               "The dedication flatters a Catholic prince. In 1610 Galileo hoped for the Church's approval.")],
             "The dedication worked. Within months Galileo left the University of Padua to become mathematician and "
             "philosopher to the Grand Duke. Much of the new science depended on patrons of this kind."),
            ("eu_enlightenment", "source_analysis",
             "How did the satellites of Jupiter help the case for the Copernican system?",
             "They showed that a planet can keep its moons while it travels",
             [("They proved by measurement that the Earth turns on its axis once a day",
               "Nothing about Jupiter's satellites measures the turning of the Earth."),
              ("They showed that Jupiter, not the Sun, stands at the center of the system",
               "Galileo says that Jupiter and its satellites travel together around the Sun."),
              ("They showed that the planets move in ellipses and not in the perfect circles of the ancients",
               "That was Kepler's finding, from the orbit of Mars. The passage says nothing about ellipses.")],
             "Critics asked how the Earth could move around the Sun and not leave the Moon behind. Jupiter was plainly "
             "moving, and it had not lost four companions."),
            ("eu_enlightenment", "source_analysis",
             "Galileo appeals to \"our sense of sight.\" Why was this a challenge to the usual teaching of natural philosophy "
             "in the universities of his time?",
             "It set new observation above the authority of ancient writers such as Aristotle",
             [("It set the study of nature above mathematics, which professors thought the only way to truth",
               "Galileo prized mathematics himself, and most professors ranked it below philosophy."),
              ("It defended Copernicus, whose system most professors had been teaching as fact for fifty years",
               "Most universities still taught an Earth at rest. That is why the argument was needed."),
              ("It relied on the ideas of Ptolemy, whom the universities had stopped reading",
               "Ptolemy's system, with the Earth at the center, was what the universities taught.")],
             "University teaching rested on Aristotle and Ptolemy and on commentary upon them. A telescope let someone say "
             "that the ancients had not seen what anyone could now see."),
        ],
    },
    {
        "id": "montagu-smallpox", "difficulty": "easy",
        "source": text(
            "A Letter from Turkey",
            "The small-pox, so fatal, and so general amongst us, is here entirely harmless, by the invention of ingrafting, "
            "which is the term they give it. There is a set of old women, who make it their business to perform the "
            "operation, every autumn ... . Every year thousands undergo this operation ... . I am patriot enough to take "
            "pains to bring this useful invention into fashion in England; and I should not fail to write to some of our "
            "doctors very particularly about it, if I knew any one of them that I thought had virtue enough to destroy such "
            "a considerable branch of their revenue, for the good of mankind.",
            "Lady Mary Wortley Montagu, wife of the British ambassador to the Ottoman Empire, letter to a friend, "
            "Adrianople, April 1, 1717"),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "What does Montagu suggest about the doctors of England?",
             "They would resist the practice, since it would cost them money",
             [("They had tried the practice and found that it killed their patients",
               "She writes as if they had not heard of it and says she would have to explain it to them."),
              ("They would welcome the practice if the crown agreed to pay for it",
               "She doubts that any of them has \"virtue enough\" to give up the money that smallpox brings."),
              ("They knew of the practice but thought it fit only for old women",
               "In the letter the old women are the ones who perform the operation in Turkey.")],
             "Smallpox was \"a considerable branch of their revenue,\" so she expects doctors to put their fees above \"the "
             "good of mankind.\""),
            ("eu_enlightenment", "source_analysis",
             "Montagu's letter differs from many European writings of its time about the Ottoman Empire mainly because it",
             "presents Ottoman women as people from whom Europe could learn",
             [("warns that the empire's armies threatened Christian Europe",
               "Such warnings were common before and after the siege of Vienna in 1683, but she gives none."),
              ("praises the sultan's government as a model for Parliament",
               "The letter is about medicine. It does not mention the sultan's rule."),
              ("relies on ancient Greek authors in place of what she had seen for herself",
               "She reports a practice of her own day that she met with while living there.")],
             "Many writers treated the empire as an enemy or a curiosity. Montagu describes a useful skill in the hands of "
             "local women and wants to carry it home."),
            ("eu_enlightenment", "causation",
             "Inoculation, and later vaccination, contributed to which change in Europe between 1700 and 1850?",
             "A growth in population as fewer children died of disease",
             [("A fall in births as parents came to prefer smaller families",
               "In most of Europe the fall in births came later, mainly after about 1870."),
              ("A fall in the share of people who lived in towns",
               "Towns grew in this period, and they grew faster as industry spread."),
              ("An end to the epidemics of cholera that had troubled Europe since the time of the Black Death",
               "The Black Death was plague. Cholera reached Europe only around 1830, and inoculation did not stop it.")],
             "Better food supply mattered more, but control of smallpox helped death rates to fall. With births still high, "
             "Europe's population grew quickly from the middle of the eighteenth century."),
        ],
    },
    {
        "id": "rousseau-wollstonecraft", "difficulty": "hard",
        "source": several("The Education of Women", [
            text("Source 1",
                 "A woman's education must therefore be planned in relation to man. To be pleasing in his sight, to win his "
                 "respect and love, to train him in childhood, to tend him in manhood, to counsel and console, to make his "
                 "life pleasant and happy, these are the duties of woman for all time, and this is what she should be taught "
                 "while she is young.",
                 "Jean-Jacques Rousseau, Émile, 1762, translated by Barbara Foxley, 1911"),
            text("Source 2",
                 "Consider, I address you as a legislator, whether, when men contend for their freedom, and to be allowed to "
                 "judge for themselves, respecting their own happiness, it be not inconsistent and unjust to subjugate "
                 "women, even though you firmly believe that you are acting in the manner best calculated to promote their "
                 "happiness? Who made man the exclusive judge, if woman partake with him the gift of reason?",
                 "Mary Wollstonecraft, A Vindication of the Rights of Woman, London, 1792, from the dedication to "
                 "Talleyrand, who had proposed a plan of public education to the French National Assembly"),
        ]),
        "questions": [
            ("eu_enlightenment", "source_analysis",
             "Which statement best describes how Wollstonecraft's reasoning answers a view like Rousseau's?",
             "She turns a principle of the Enlightenment against a conclusion that many of its writers accepted",
             [("She sets the teaching of the churches against the Enlightenment's trust in reason",
               "She appeals to reason itself, \"the gift of reason,\" which she says that women share."),
              ("She claims that women are by nature wiser than men and so better fitted to govern",
               "She asks for the same standard for both and claims no superiority."),
              ("She denies that women have duties as mothers, which Rousseau had put first",
               "Nothing here denies such duties. Elsewhere she argues that educated women make better mothers.")],
             "Thinkers of the Enlightenment held that beings with reason may judge for themselves. Wollstonecraft asks why "
             "that should stop at men, and calls the exception \"inconsistent and unjust.\""),
            ("eu_revolution", "source_analysis",
             "Which situation in France best explains why Wollstonecraft addressed a French legislator in 1792?",
             "The Revolution had proclaimed the rights of man but left women without a vote",
             [("The Jacobins had just given women the vote, and she wished to see the law kept",
               "No revolutionary government gave women the vote. In 1793 the Jacobins closed the women's clubs."),
              ("Napoleon's legal code had put wives under the control of their husbands",
               "The Napoleonic Code came in 1804, twelve years after she wrote."),
              ("The king had restored the old regime, and she hoped to win over one of his ministers",
               "In 1792 the monarchy was about to fall. No restoration came until 1814.")],
             "France was writing its laws anew, and she still hoped to change them. Talleyrand's report had offered girls "
             "mainly an education for the home, though its authors claimed to speak for universal rights."),
            ("eu_enlightenment", "source_analysis",
             "Which evidence would best support the claim that women had a larger part in the Enlightenment than Source 1 "
             "would allow them?",
             "Letters showing that women chose the guests and led the talk at Paris salons",
             [("Paintings of the time that show mothers at home teaching their children to read",
               "Such scenes agree with Source 1, which gives women the training of the young."),
              ("Records showing that the French Academy elected its members for life",
               "The Academy admitted no women until the twentieth century, so its rules would not help the claim."),
              ("Law codes that let a husband manage the property his wife had brought to the marriage",
               "That is evidence of women's legal limits, not of their part in the life of ideas.")],
             "Hostesses such as Madame Geoffrin and Julie de Lespinasse brought the philosophes together, set topics and "
             "guided discussion. That is a public part in ideas, not one planned \"in relation to man.\""),
        ],
    },
    # ------------------------------------------------------------------ Unit 5
    {
        "id": "equiano-commerce", "difficulty": "hard",
        "source": text(
            "An Endless Field of Commerce",
            "As the inhuman traffic of slavery is to be taken into the consideration of the British legislature, I doubt not, "
            "if a system of commerce was established in Africa, the demand for manufactures would most rapidly augment, as "
            "the native inhabitants will insensibly adopt the British fashions, manners, customs, &c. ... A commercial "
            "intercourse with Africa opens an inexhaustible source of wealth to the manufacturing interests of Great "
            "Britain, and to all which the slave trade is an objection. ... The abolition of slavery, so diabolical, will "
            "give a most rapid extension of manufactures, which is totally and diametrically opposite to what some "
            "interested people assert.",
            "Olaudah Equiano, a formerly enslaved man living in England, The Interesting Narrative of the Life of Olaudah "
            "Equiano, London, 1789"),
        "questions": [
            ("eu_revolution", "source_analysis",
             "Earlier in the book Equiano describes the cruelty of slavery at length. Why did he most likely close with the "
             "argument in this passage?",
             "He wanted the support of lawmakers and manufacturers whom moral appeals had not moved",
             [("He had come to believe that the trade, though cruel, had on the whole been good for Africa",
               "He still calls the traffic \"inhuman\" and slavery \"diabolical.\""),
              ("He hoped to sell copies of the book to merchants who dealt in enslaved people",
               "He calls the trade inhuman and says that such people are wrong. This is no attempt to flatter them."),
              ("He accepted the view that Parliament could act on commerce but not on moral questions",
               "He mentions Parliament's coming debate and sets no such limit on it.")],
             "The slave trade was about to come before Parliament. Readers who shrugged at suffering might still listen to a "
             "promise of new customers, so he adds interest to conscience."),
            ("eu_revolution", "source_analysis",
             "The \"interested people\" to whom Equiano refers were most likely",
             "West India planters and slave traders who warned that abolition would ruin British commerce",
             [("Quakers and other petitioners who objected on religious grounds to buying sugar",
               "Quakers were among the first to oppose the trade, so they were Equiano's allies."),
              ("Factory owners who feared that African cloth would drive British goods from the market",
               "He expects manufacturers to gain and hopes to win them over."),
              ("African rulers who refused to trade with any British ship",
               "He is answering a claim made in Britain about the effects of abolition there.")],
             "\"Interested\" here means having money at stake. The West India lobby told Parliament that ports, shipping and "
             "the sugar islands all depended on the slave trade."),
            ("eu_industry", "causation",
             "Equiano's hopes for Africa come closest to which pattern in British history of the 1800s?",
             "The search for markets for factory goods and for raw materials",
             [("The use of the Navigation Acts to keep foreign ships out of colonial ports",
               "Those laws belonged to the older mercantilist system and were repealed in 1849."),
              ("The building of tariff walls to protect British industry from its rivals abroad",
               "Britain moved toward free trade in the middle of the century. Tariffs mattered more to its rivals."),
              ("The transfer of cotton spinning from Lancashire to new mills along the African coast",
               "No such transfer took place. Britain bought raw cotton abroad and sold finished cloth.")],
             "He imagines Africa as a market for British manufactures. Industrial Britain did go looking for such markets, "
             "though it often did so through empire, which is not what he had in mind."),
        ],
    },
    {
        "id": "burke-paine", "difficulty": "medium",
        "source": several("Two Views of the French Revolution", [
            text("Source 1",
                 "I thought ten thousand swords must have leaped from their scabbards to avenge even a look that threatened "
                 "her [Queen Marie Antoinette] with insult. But the age of chivalry is gone. That of sophisters, economists, "
                 "and calculators has succeeded; and the glory of Europe is extinguished forever. Never, never more, shall "
                 "we behold that generous loyalty to rank and sex, that proud submission, that dignified obedience ... .",
                 "Edmund Burke, member of the British Parliament, Reflections on the Revolution in France, 1790"),
            text("Source 2",
                 "Not one glance of compassion, not one commiserating reflection that I can find throughout his book, has he "
                 "[Burke] bestowed on those who lingered out the most wretched of lives, a life without hope in the most "
                 "miserable of prisons. ... He pities the plumage, but forgets the dying bird.",
                 "Thomas Paine, Rights of Man, 1791. The prison is the Bastille."),
        ]),
        "questions": [
            ("eu_revolution", "source_analysis",
             "What is Paine's main charge against Burke in Source 2?",
             "He mourns the show of monarchy and ignores the people who suffered under it",
             [("He praises the queen's beauty but admits that she had ruled France badly",
               "Burke makes no such admission in Source 1, and Paine does not say that he does."),
              ("He defends the Bastille as a place where dangerous men deserved to be held",
               "Paine complains of Burke's silence about the prisoners, not of a defense of the prison."),
              ("He blames the common people for a revolution that the nobles had begun",
               "Who began the Revolution is not the subject of either passage.")],
             "The plumage is the splendor of court and rank. The dying bird is the suffering people, and above all the prisoners, on "
             "whom Burke has spent \"not one glance of compassion.\""),
            ("eu_revolution", "source_analysis",
             "Burke's book became a founding text of which way of thinking about politics?",
             "Conservatism, which trusts inherited institutions more than abstract principles",
             [("Liberalism, which holds that government rests on the equal rights of individuals",
               "That is closer to Paine. Burke distrusted rights stated in the abstract."),
              ("Utilitarianism, which judges each law by the happiness that it produces",
               "That is Bentham's doctrine, and it is just the kind of calculation that Burke scorns here."),
              ("Socialism, which sees the struggle between classes as the engine of history",
               "Burke defends loyalty to rank, and he wrote before socialism took shape.")],
             "He values \"loyalty to rank\" and \"dignified obedience\" and fears \"calculators\" who would design society "
             "afresh. Conservatives after 1815 drew on this trust in tradition."),
            ("eu_absolutism", "source_analysis",
             "Burke approved of the Glorious Revolution of 1688. How could he do so and still condemn the French Revolution?",
             "He saw 1688 as a defense of old rights and 1789 as a break with the past",
             [("He thought that Protestants might remove a king but that Catholics might not",
               "His case rested on tradition and good order. He was a friend to Catholic rights in Ireland."),
              ("He believed that 1688 had given all Englishmen the vote, so no further change was needed",
               "Few men could vote after 1688, and Burke did not wish to widen the vote."),
              ("He admired 1688 because it had put an end to the House of Lords and to noble titles",
               "The Lords and the titles remained, which was part of what he admired.")],
             "In Burke's view the men of 1688 kept the ancient constitution by replacing one king. The French were pulling "
             "down their institutions to build new ones from theory."),
        ],
    },
    {
        "id": "police-letter-stael", "difficulty": "hard",
        "source": text(
            "The Minister Replies",
            "You must not seek for the cause of the order which I have signified to you, in the silence which you have "
            "observed with regard to the emperor in your last work; that would be a great mistake; he could find no place "
            "there which was worthy of him ... . It has appeared to me that the air of this country did not at all agree "
            "with you, and we are not yet reduced to seek for models in the nations whom you admire.\n\n"
            "Your last work is not at all French; it is by my orders that the impression has been seized. I regret the loss "
            "which it will occasion to the bookseller; but it is not possible for me to allow it to appear.",
            "The Duke of Rovigo, Napoleon's minister of police, to the writer Germaine de Staël, Paris, October 3, 1810, "
            "confirming that she must leave France. Her book, On Germany, praised German literature and thought. Printed in her Ten "
            "Years' Exile, English translation, 1821"),
        "questions": [
            ("eu_revolution", "source_analysis",
             "The minister denies that Staël was punished for her silence about Napoleon. A historian would most reasonably "
             "read this denial as",
             "a sign that her failure to praise the emperor had been noticed and resented",
             [("proof that Napoleon himself knew nothing of the order against her",
               "The minister takes the order on himself, but that proves nothing about what the emperor knew."),
              ("evidence that the police had seized the book before reading any of it",
               "He describes the book as un-French and knows what it leaves out, so someone had read it."),
              ("an offer to let the book appear if she would add a chapter on French writers",
               "He makes no offer: \"it is not possible for me to allow it to appear.\"")],
             "No one had to raise the point. That he brings it up only to deny it, and with sarcasm, suggests that the "
             "silence had offended. Official letters often reveal most in what they protest."),
            ("eu_revolution", "source_analysis",
             "The letter would be most useful as evidence for which judgment of Napoleon's rule?",
             "It kept legal equality from the Revolution but gave up freedom of expression",
             [("It returned the control of books and schools to the Catholic Church",
               "The state did the censoring. The Concordat gave the Church no such control."),
              ("It ended the Revolution's reforms and restored the privileges of the old nobility",
               "Napoleon kept men equal before the law and careers open to talent, whatever titles he created."),
              ("It left matters of culture to the prefects, who acted without direction from Paris",
               "The order came from a minister in Paris, and prefects were agents of the center.")],
             "The Civil Code kept men equal before the law. Yet a minister could seize a printed book and send its author out "
             "of the country by letter, with no trial at all."),
            ("eu_nationalism", "causation",
             "On Germany praised writers who valued feeling, folk tradition and the spirit of each people. Which later "
             "development drew most on such ideas?",
             "Movements that defined a nation by its shared language, songs and past",
             [("The settlement of 1815, which drew borders so as to balance the great powers",
               "The men at Vienna paid little attention to language or national feeling."),
              ("The spread of positivism, which took natural science as the model for all knowledge",
               "Positivists trusted measurement and law. Romantics prized feeling and what is particular."),
              ("The campaign for free trade, which hoped to join all nations in one market",
               "Free traders thought of nations as customers with common needs, not as peoples with separate spirits.")],
             "Romantic interest in a people's language, tales and history gave nationalists their raw material. German "
             "writers, the Grimms among them, collected it, and politicians later put it to use."),
        ],
    },
    # ------------------------------------------------------------------ Unit 6
    {
        "id": "ireland-census", "difficulty": "easy",
        "source": figure(line_graph(
            "Population of Ireland at each census from 1821 to 1901. A census was taken every ten years. "
            "Source: censuses of Ireland.",
            "Census year", "Millions", (1821, 1901, 20), (0, 10, 2),
            [("Ireland", [(1821, 6.8), (1831, 7.8), (1841, 8.2), (1851, 6.6), (1861, 5.8), (1871, 5.4), (1881, 5.2),
                          (1891, 4.7), (1901, 4.5)])])),
        "questions": [
            ("eu_industry", "causation",
             "The change shown between the censuses of 1841 and 1851 followed most directly from which event?",
             "The repeated failure of the potato crop on which the poor lived",
             [("The closing of Irish coal mines after railways brought in cheaper English coal",
               "Ireland had little coal mining. Most of its people lived from the land."),
              ("The defeat of an Irish rising, followed by the execution of many thousands",
               "A small rising in 1848 was quickly put down, and its leaders were transported, not executed."),
              ("The outbreak of war with France, which took young men into the army",
               "Britain and France were at peace in the 1840s.")],
             "Blight ruined much of the crop from 1845 on. About a million people died of hunger and disease, and a million "
             "or more left the country. British relief was slow and limited."),
            ("eu_industry", "causation",
             "Why did Ireland's population go on falling for decades after the 1840s?",
             "Many still emigrated, and those who stayed married later or not at all",
             [("Fighting in the Land War between tenants and landlords drove most farmers abroad",
               "The Land War began in 1879, after thirty years of decline, and its main weapons were rent strikes and "
               "boycotts."),
              ("The government cleared whole counties to make room for English and Scottish settlers",
               "That recalls the plantations of the 1500s and 1600s, not the Ireland of Queen Victoria."),
              ("Landlords moved their tenants to new factory towns in the south and west",
               "Outside the northeast Ireland gained few factories. Those who left the land mostly left Ireland.")],
             "After the famine, families avoided dividing a farm among several children. One child took over the land, often "
             "marrying late, and others sailed for America or Britain."),
            ("eu_industry", "source_analysis",
             "How does the trend that the chart shows after 1841 compare with that of Europe as a whole?",
             "It was unusual, because the population of most of Europe was rising",
             [("It was typical, because most of Europe lost people to the Americas",
               "Millions did leave, but births outran departures and deaths nearly everywhere else."),
              ("It was typical of regions in which industry was growing quickly",
               "Industrial regions such as Lancashire and the Ruhr gained people. Most of Ireland was rural."),
              ("It was unusual, because no other European country sent emigrants overseas in large numbers",
               "Germany, Italy and Norway, among others, also sent many. What was unusual was the shrinking total.")],
             "Europe's population grew strongly in the nineteenth century, and Britain's about doubled between 1841 and 1901. "
             "Ireland's fell by almost half."),
        ],
    },
    {
        "id": "greek-revolt", "difficulty": "medium",
        "source": text(
            "Warships for the Greeks",
            "When the Greeks rose against the Ottoman sultan in 1821, the statesmen who had restored order at Vienna six "
            "years earlier knew what they thought. Subjects were in revolt against their lawful ruler, and the ruler's "
            "religion did not alter the principle. The tsar, who shared the rebels' Orthodox faith, disowned their leader. "
            "The public thought otherwise. People raised on Homer gave money for the descendants of Achilles. Byron went to "
            "Greece and died there of fever in 1824, and that same year Delacroix showed Paris the victims of the massacre "
            "on Chios. Ministers were embarrassed, but embarrassment does not send warships. What did was the fear, in "
            "London and in Paris, that a new tsar would settle the matter alone. In October 1827 British, French and Russian "
            "ships destroyed the Ottoman and Egyptian fleet at Navarino. Three great powers had not come out for liberty. "
            "They had come out to keep an eye on one another.",
            OURS),
        "questions": [
            ("eu_industry", "source_analysis",
             "According to the author, what best explains the decision of the powers to act against the Ottoman fleet?",
             "Rivalry among the powers themselves counted for more than sympathy with the Greeks",
             [("Poets and painters stirred the public until ministers had no choice but to act",
               "The author says that the public embarrassed ministers, \"but embarrassment does not send warships.\""),
              ("Loyalty to fellow Christians led the three rulers to forget their quarrels",
               "The author says that the ruler's religion \"did not alter the principle\" and stresses distrust."),
              ("The three governments wished to spread constitutions to the lands of the sultan",
               "The author says plainly that the powers \"had not come out for liberty.\"")],
             "The turning point in the passage is the fear \"that a new tsar would settle the matter alone.\" Britain and "
             "France joined Russia partly in order to hold it back."),
            ("eu_industry", "source_analysis",
             "The response of artists and the public to the Greek revolt is best understood in the context of which movement?",
             "Romanticism, with its love of heroic struggle and of a people's distant past",
             [("Realism, with its close attention to the daily lives of ordinary working people",
               "Realism became a leading style around the middle of the century, and heroes were not its subject."),
              ("Socialism, with its call for workers of all countries to unite against their rulers",
               "Those who gave money saw the Greeks as heirs of Achilles, not as members of a working class."),
              ("Positivism, with its trust in facts gathered by scientific method",
               "Positivism took shape later, and the appeal of the Greek cause was to feeling.")],
             "A poet who dies for a cause, a canvas full of suffering and a nation with an ancient past were all close to the "
             "Romantic heart. Byron and Delacroix are among the movement's best-known names."),
            ("eu_industry", "source_analysis",
             "How did the outcome of the Greek revolt differ most from that of the revolts of the 1820s in Naples, Spain and "
             "Russia?",
             "The Greeks won with foreign help, while the others were crushed",
             [("The Greeks were defeated, while the others won lasting constitutions",
               "Greece was recognized as independent in 1830. The constitutions won in Naples and Spain did not last."),
              ("The Greeks restored an absolute monarch, while the others set up republics",
               "Greece did later receive a king, but the other three revolts ended in the return of the old order."),
              ("The Greeks won without outside aid, while the others called in the great powers",
               "Navarino was a victory of British, French and Russian ships.")],
             "Austrian troops ended the revolt in Naples in 1821, French troops ended the one in Spain in 1823, and Nicholas "
             "I put down the Decembrists. Greece was the exception, and that weakened the system of 1815."),
        ],
    },
    # ------------------------------------------------------------------ Unit 7
    {
        "id": "maternity-letters", "difficulty": "easy",
        "source": text(
            "A Working Woman Writes",
            "One of the difficulties I experienced during pregnancy was saving the doctor's fee out of the small wage, which "
            "was only just enough each week for ordinary expenses. Thanks to the Maternity Benefit, a woman now knows she is "
            "provided for at the time.\n\n"
            "I have had six children, all living, and what a terrible time it is, to be sure, especially during the last two "
            "months ... . I did fairly well for a working man's wife, but the recollection is anything but pleasant. Fancy "
            "bending over a washing-tub, doing the family washing perhaps an hour or two before baby is born. I think a "
            "woman in that condition should be considered unable to do heavy work for quite six weeks previous to the birth "
            "of her child.",
            "An unnamed member of the Women's Co-operative Guild, in Maternity: Letters from Working-Women, collected by the "
            "Guild, London, 1915. The Maternity Benefit was a payment under the National Insurance Act of 1911."),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "The Women's Co-operative Guild most likely published letters like this one in order to",
             "persuade the government to do more for the health of mothers",
             [("show employers that married women were eager to return to factory work",
               "The writer describes unpaid labor at home and asks for rest, not for a job."),
              ("raise money for private charities that would take the place of state aid",
               "The writer welcomes a benefit set up by law, and the Guild had campaigned for it."),
              ("advise young women to avoid marriage and stay in paid work",
               "She says that mothers need help. She gives no advice against marriage.")],
             "Letters in the women's own words were evidence that ministers and voters could not easily brush aside. The "
             "Guild had pressed for the Maternity Benefit and wanted a wider scheme of care."),
            ("eu_industry", "causation",
             "The Maternity Benefit was part of which wider change in European politics between about 1880 and 1914?",
             "States began to insure workers against sickness, accident and old age",
             [("States cut their spending on the poor and left relief to the churches",
               "Spending on social welfare rose in these years, in Britain and Germany above all."),
              ("Socialist parties took power by revolution in the leading industrial countries",
               "Socialist parties grew, but none held power in Britain or Germany before 1914."),
              ("Governments took over the largest factories and paid their workers directly",
               "Private ownership of industry remained the rule until long after 1914.")],
             "Bismarck's Germany began with sickness insurance in 1883. Britain's act of 1911 followed the German example. "
             "Governments hoped for healthier workers and also hoped to weaken the appeal of socialism."),
            ("eu_nationalism", "source_analysis",
             "The letter challenges the middle-class ideal of the home as a woman's separate and sheltered sphere mainly by "
             "showing that",
             "for a poor wife the home was a place of heavy labor and worry over money",
             [("working-class wives usually earned more than their husbands did",
               "The family lived on \"the small wage\" of the husband. Women's pay, where they had any, was lower."),
              ("poor families hired servants to do the hardest tasks of the household",
               "She did the washing herself, even on the day of a birth."),
              ("working-class women cared little for their children or for family life",
               "Her worry is for the health of mother and child.")],
             "The ideal pictured a wife at leisure, protected from the world of work. This writer bends over a washing-tub "
             "within hours of giving birth and saves pennies for the doctor."),
        ],
    },
    {
        "id": "kandinsky-insecurity", "difficulty": "hard",
        "source": text(
            "A Hidden Fear",
            "In science these men are positivists, only recognizing those things that can be weighed and measured. Anything "
            "beyond that they consider as rather discreditable nonsense, that same nonsense about which they held yesterday "
            "the theories that today are proven. ... But despite their patent and well-ordered security, despite their "
            "infallible principles, there lurks in these higher segments [the educated] a hidden fear, a nervous trembling, "
            "a sense of insecurity. ... They say to themselves: \"If the science of the day before yesterday is rejected by "
            "the people of yesterday, and that of yesterday by us of today, is it not possible that what we call science now "
            "will be rejected by the men of tomorrow?\"",
            "Wassily Kandinsky, a Russian painter working in Germany, Concerning the Spiritual in Art, Munich, 1911, "
            "translated by M. T. H. Sadler, 1914"),
        "questions": [
            ("eu_nationalism", "causation",
             "Which development of the years around 1900 best explains why an educated European might feel the insecurity that "
             "Kandinsky describes?",
             "Discoveries in physics that unsettled accepted ideas of matter, space and time",
             [("The success of the churches in winning back control of most European universities",
               "The trend ran the other way. Universities and schools were becoming more secular."),
              ("The general rejection of evolution by biologists after the death of Darwin",
               "Biologists argued over how evolution worked, but few rejected evolution itself."),
              ("The failure of industry to recover from the long depression of the 1870s",
               "Industry had grown strongly again by 1900. The fear in the passage concerns knowledge, not trade.")],
             "X-rays, radioactivity, the electron and then Einstein's relativity upset a picture of nature that had seemed "
             "nearly complete. If atoms could break down, other certainties might too."),
            ("eu_nationalism", "source_analysis",
             "How does Kandinsky's criticism of the positivists support the kind of painting for which he became known?",
             "If reality is more than what can be measured, art need not picture visible objects",
             [("If science is always changing, painters should go back to exact copies of nature",
               "He was moving away from the copying of nature and toward abstraction."),
              ("If the public is afraid, painters should comfort it with familiar scenes from the Bible",
               "He speaks of an inner truth. He does not ask for a return to church art."),
              ("If theories soon go out of date, painters should turn to the politics of the day",
               "Politics is not the remedy he offers, and his abstract works have no such subject.")],
             "The title of the book gives his answer: art should express the spiritual. In these years he painted some of the "
             "first abstract pictures, in which color and line do not have to stand for things."),
            ("eu_nationalism", "source_analysis",
             "Which thinker's outlook does Kandinsky's passage most directly reject?",
             "Auguste Comte, who based all knowledge on observed facts",
             [("Friedrich Nietzsche, who doubted that reason and progress could give life a meaning",
               "Nietzsche shares much of Kandinsky's distrust of a confident age of science."),
              ("Henri Bergson, who set intuition above analysis as a way to grasp life",
               "Bergson's view is close to Kandinsky's and is no target of the passage."),
              ("Sigmund Freud, who argued that much of the mind lies hidden from reason",
               "A \"hidden fear\" beneath a calm surface sounds closer to Freud than opposed to him.")],
             "Comte gave positivism its name. Kandinsky describes the positivist as a person who calls whatever cannot be "
             "\"weighed and measured\" nonsense, and then shows that confidence shaking."),
        ],
    },
    {
        "id": "gandhi-home-rule", "difficulty": "medium",
        "source": text(
            "Who Keeps the English in India?",
            "The English have not taken India; we have given it to them. They are not in India because of their strength, but "
            "because we keep them. ... They came to our country originally for purposes of trade. ... They had not the "
            "slightest intention at the time of establishing a kingdom. Who assisted the Company's officers? Who was tempted "
            "at the sight of their silver? Who bought their goods? History testifies that we did all this. ... When our "
            "princes fought among themselves, they sought the assistance of Company Bahadur [the East India Company].",
            "M. K. Gandhi, Indian Home Rule, written in Gujarati in 1909 and put into English by Gandhi himself"),
        "questions": [
            ("eu_nationalism", "source_analysis",
             "Gandhi's claim that Indians \"keep\" the English in India mainly prepares the reader for which conclusion?",
             "Indians could end British rule by ceasing to cooperate with it",
             [("Indians could end British rule only by building an army of their own",
               "Gandhi rejected violence. If rule rests on consent and not on strength, arms are beside the point."),
              ("Indians should be grateful for the order that the English had brought",
               "He asks how the English came to rule. He does not thank them for it."),
              ("Indians should restore the princes who had been cheated of their thrones by the Company",
               "He blames the princes, whose quarrels brought the Company in.")],
             "If British power depends on Indian help, then withdrawing the help is a weapon. The idea lay behind the "
             "campaigns of non-cooperation that he led after the First World War."),
            ("eu_nationalism", "source_analysis",
             "How does Gandhi's account differ most from the case that British supporters of empire commonly made around 1900?",
             "It traces British rule to trade and Indian consent, not to a civilizing duty",
             [("It says that the British took India in a single war of conquest",
               "He says that the English did not take India at all."),
              ("It says that the empire cost British taxpayers more than it returned",
               "Some British critics said so, but Gandhi does not discuss the cost to Britain."),
              ("It says that Indians were content with foreign rule and asked for no change",
               "The book is an argument for home rule. Contentment was a claim of the empire's defenders.")],
             "Kipling's poem on the white man's burden and similar writings presented empire as a service to the ruled. Gandhi "
             "describes merchants with silver and goods, and Indians who let them in."),
            ("eu_nationalism", "causation",
             "Which circumstance of the 1700s did most to open the way for the East India Company in the manner Gandhi "
             "describes?",
             "The decline of the Mughal Empire, which left regional rulers competing for power",
             [("The transfer of India to the British crown after a great rebellion of soldiers and princes",
               "That happened in 1858 and ended the Company's rule. It did not open the way for it."),
              ("The opening of the Suez Canal, which brought British troops within a few weeks' sail",
               "The canal opened in 1869, when most of India was already under British control."),
              ("The rise of the Marathas, who brought the whole of India under one strong ruler",
               "The Marathas became a great power, but they never held all of India, and their chiefs were often rivals.")],
             "As central power weakened after 1707, princes fought one another and sought allies with trained troops. The "
             "British and the French companies both sold their help, and the British gained the most."),
        ],
    },
    # ------------------------------------------------------------------ Unit 8
    {
        "id": "goldman-russia", "difficulty": "hard",
        "source": text(
            "A Revolution Lost",
            "For several months following October they [the Bolsheviks] suffered the popular forces to manifest themselves, "
            "the people carrying the Revolution into ever-widening channels. But as soon as the Communist Party felt itself "
            "sufficiently strong in the government saddle, it began to limit the scope of popular activity. All the "
            "succeeding acts of the Bolsheviki, all their following policies, changes of policies, their compromises and "
            "retreats, their methods of suppression and persecution, their terrorism and extermination of all other "
            "political views—all were but the means to an end: the retaining of the State power in the hands of the "
            "Communist Party.",
            "Emma Goldman, My Further Disillusionment in Russia, New York, 1924. Goldman, an anarchist deported from the "
            "United States, lived in Soviet Russia in 1920 and 1921."),
        "questions": [
            ("eu_wwi", "source_analysis",
             "What makes Goldman's testimony especially useful to a historian of opposition to the Bolsheviks?",
             "She had welcomed the Revolution, so her criticism comes from the left",
             [("She had fought for the Whites, so she knew the plans of the armies that opposed Lenin",
               "She was an anarchist and had no part in the White armies, which wanted an older order back."),
              ("She had no political beliefs, so her account can be taken as that of a neutral reporter",
               "She was a lifelong anarchist who distrusted every state, and a reader should allow for that."),
              ("She had sat on the party's Central Committee, so she could quote its secret records",
               "She never belonged to the party. She judged it as an outsider who had hoped for better.")],
             "Attacks by monarchists or foreign governments are easy to predict. A revolutionary who praises what the people "
             "did after October and blames the party for ending it shows a different kind of opposition."),
            ("eu_wwi", "causation",
             "Which event would best serve Goldman as an example of the party's drive to \"limit the scope of popular "
             "activity\"?",
             "The crushing of the Kronstadt sailors, who had asked for freely elected soviets",
             [("The Treaty of Brest-Litovsk, which gave up western lands to end the war with Germany",
               "The treaty was a bitter compromise with a foreign power, not an act against popular movements."),
              ("The start of the New Economic Policy, which let peasants sell their surplus grain",
               "That policy loosened control over the economy, though it left the party's political power untouched."),
              ("The fall of the tsar after strikes and mutinies in Petrograd",
               "That was popular activity at its height, months before the Bolsheviks took power.")],
             "In March 1921 sailors who had once been the pride of the Revolution demanded new elections and free speech for "
             "workers and left-wing parties. The Red Army stormed their fortress. Goldman was in Petrograd at the time."),
            ("eu_wwi", "source_analysis",
             "How would Lenin most likely have answered the charge in the last lines of the passage?",
             "A disciplined party must hold power on behalf of the workers until the Revolution is safe",
             [("Power must pass at once from the party to local soviets that anyone may join",
               "That is close to what Goldman and the Kronstadt sailors wanted."),
              ("Russia must first live through a long age of capitalism before workers can rule",
               "That was the view of the Mensheviks, whom Lenin had opposed for years."),
              ("Socialism should be brought about by winning elections in a parliament of many parties",
               "Lenin dissolved the elected Constituent Assembly in January 1918. Moderate socialists held this view.")],
             "Lenin had argued since 1902 that a small party of committed revolutionaries should lead the working class. In "
             "the civil war he defended one-party rule as the only protection against the return of the old order."),
        ],
    },
    {
        "id": "weimar-votes", "difficulty": "medium",
        "source": table(
            "Percent of the vote in three elections to the German Reichstag: May 1928, September 1930 and July 1932. "
            "\"Liberals\" adds together the two main liberal parties. Small parties are left out. Source: official results, "
            "rounded.",
            ["Party", "1928", "1930", "1932"],
            [["Nazis", 3, 18, 37], ["Social Democrats", 30, 25, 22], ["Communists", 11, 13, 14],
             ["Catholic Center", 12, 12, 12], ["Nationalists", 14, 7, 6], ["Liberals", 14, 8, 2]]),
        "questions": [
            ("eu_wwii", "causation",
             "Which development best explains the change in the Nazi share of the vote between 1928 and 1930?",
             "A world slump that had begun to put millions of Germans out of work",
             [("A runaway inflation that had just wiped out the savings of the middle class",
               "The great inflation came in 1923. By 1928 the currency had long been stable, though the memory lasted."),
              ("The French occupation of the Ruhr, which had united Germans in anger",
               "French troops entered the Ruhr in 1923 and had left by 1925."),
              ("The choice of Hitler as chancellor, which gave his party control of the radio",
               "Hitler became chancellor in January 1933, after all three elections in the table.")],
             "American loans dried up after the crash of 1929, and German unemployment climbed. A party that had been marginal "
             "in good times now drew voters who had lost faith in the others."),
            ("eu_wwii", "source_analysis",
             "Which statement about the three elections is best supported by the table?",
             "The Center kept its voters far better than the Nationalists and the Liberals did",
             [("The Nazis gained mainly from a collapse of the Communist vote",
               "The Communist share rose at each election, from 11 to 14 percent."),
              ("The Social Democrats and the Communists together won more of the vote in 1932 than in 1928",
               "Together they had 41 percent in 1928 and 36 percent in 1932."),
              ("The Nazis won an outright majority of the vote in July 1932",
               "They won 37 percent. They were the largest party but far short of half.")],
             "The Center held at 12 percent. The Nationalists fell from 14 to 6 and the Liberals from 14 to 2, which suggests "
             "that many Protestant middle-class voters moved to the Nazis."),
            ("eu_wwii", "causation",
             "What did the result of July 1932 mean for the government of the republic?",
             "Parties hostile to it had won over half the vote, so no majority could be found to defend it",
             [("The Center and the Liberals could now form a majority without the help of the extremes",
               "Together they had 14 percent of the vote."),
              ("The president no longer needed emergency decrees, since a stable majority had been elected",
               "There was no stable majority, and chancellors went on governing by decree."),
              ("The Social Democrats and the Communists agreed to govern together to keep Hitler out",
               "The two parties were bitter enemies. The Communists denounced the Social Democrats as a kind of fascist.")],
             "The Nazis and the Communists had 51 percent between them, and they agreed on nothing except their hatred of the "
             "republic. Power passed to the circle around President Hindenburg, which named Hitler chancellor in 1933."),
        ],
    },
    # ------------------------------------------------------------------ Unit 9
    {
        "id": "truman-1951", "difficulty": "hard",
        "source": text(
            "An Electrifying Result",
            "The best way to stop subversion by the Kremlin is to strike at the roots of social injustice and economic "
            "disorder. People who have jobs, homes, and hopes for the future will defend themselves against the underground "
            "agents of the Kremlin. ... In Europe the Marshall plan has had an electrifying result. As European recovery "
            "progressed, the strikes led by the Kremlin's agents in Italy and France failed. All over Western Europe the "
            "Communist Party took worse and worse beatings at the polls. ... [The countries aided] are now ready to use this "
            "strength in helping to build a strong combined defense against aggression.",
            "President Harry S. Truman, State of the Union address to the United States Congress, January 8, 1951"),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "Which point most limits the passage as evidence of why Communist parties lost ground in western Europe?",
             "Truman was defending his own policy to a Congress that had to pay for it",
             [("Truman spoke before any aid from the Marshall Plan had reached Europe",
               "Aid began in 1948, almost three years before this address."),
              ("Truman was speaking mainly to European voters, whom he hoped to win away from Communism",
               "His audience was Congress and the American public, and the elections that he mentions were over."),
              ("Truman does not say which parties had won the votes that the Communists lost",
               "That is a gap in the story, but it gives no reason to doubt the cause that he names.")],
             "He had every reason to give American aid the credit. A historian would also weigh recovery that was already "
             "under way, the work of the European governments, and Soviet conduct such as the coup in Prague in 1948."),
            ("eu_wwii", "source_analysis",
             "The policy that Truman describes differs most from American policy toward Europe in the 1920s in that the "
             "United States now",
             "committed public funds and joined a lasting military alliance in Europe",
             [("lent money to Germany through private banks and stayed out of alliances",
               "That describes the 1920s, when the Dawes Plan brought in loans from private investors."),
              ("demanded full payment of war debts before it would discuss new aid",
               "Washington pressed for war debts in the 1920s. The Marshall Plan was mostly grants."),
              ("entered the League of Nations and took a permanent seat on its council",
               "The United States never joined the League, which had been wound up by 1946.")],
             "After 1919 the Senate rejected the Treaty of Versailles, and the country avoided commitments in Europe. After "
             "1945 came the Marshall Plan and, in 1949, the North Atlantic Treaty, the \"combined defense\" of the passage."),
            ("eu_coldwar", "causation",
             "How did the Soviet Union respond in eastern Europe to the program that Truman praises?",
             "It kept its satellites out and tied their economies to its own",
             [("It let Poland and Czechoslovakia take part, in the hope of sharing in the aid",
               "Both showed interest in 1947, and Moscow made them withdraw."),
              ("It pulled its troops out of eastern Germany to win goodwill in the West",
               "Soviet troops stayed until the 1990s."),
              ("It offered larger grants of its own to France and Italy, which turned them down",
               "The Soviet Union was itself badly damaged by the war and made no such offer.")],
             "Stalin saw the plan as a way to draw eastern Europe into the American orbit. Trade agreements with Moscow "
             "followed, and in 1949 Comecon, so the economic division of Europe hardened along with the political one."),
        ],
    },
    {
        "id": "guest-workers", "difficulty": "medium",
        "source": text(
            "The Guests Who Stayed",
            "In the 1950s West German factories began to run short of hands, and the government went looking for more. It "
            "signed a recruitment agreement with Italy in 1955, with Spain and Greece in 1960 and with Turkey in October "
            "1961, two months after the Berlin Wall had cut off the flow of workers from the East. The word people used, "
            "Gastarbeiter, guest worker, held a promise to the voters: guests go home. Employers liked the promise less. A "
            "man who had learned his machine was worth keeping, and contracts were extended. When Bonn stopped recruiting in "
            "1973, as the oil crisis began, the effect was not what it had planned. A Turkish worker who left might never be let back "
            "in, so many stayed and sent for their wives and children. A policy written for single men with suitcases had "
            "made neighborhoods and, in time, citizens, though the law was slow to use that last word.",
            OURS),
        "questions": [
            ("eu_coldwar", "source_analysis",
             "What does the author argue about the decision to stop recruiting in 1973?",
             "It turned many temporary workers into permanent residents",
             [("It ended the presence of foreign workers within a few years",
               "That was the hope of some voters. The author says that many workers stayed and brought families."),
              ("It was forced on the government by employers who no longer wanted foreign workers",
               "The author says that employers wanted to keep the workers they had trained."),
              ("It was a reply to the building of the Berlin Wall",
               "The Wall went up in 1961 and helped to start recruitment in Turkey, not to end it.")],
             "Workers had been able to come and go. Once the door was closing, leaving became a risk, so many settled and "
             "\"sent for their wives and children.\""),
            ("eu_coldwar", "causation",
             "West Germany's need for foreign workers in the 1950s and 1960s arose most directly from",
             "fast economic growth at a time when few Germans were left without work",
             [("a flight of West German workers to better-paid jobs in the East",
               "The movement was from East to West until the Wall was built."),
              ("a European Community rule that each member take a fixed number of migrants",
               "There was no such quota. Turkey was not a member, and West Germany recruited by treaty."),
              ("the breakup of the German colonial empire, which had supplied its factories with labor",
               "Germany lost its colonies after the First World War, and they had never staffed its factories.")],
             "The postwar boom, often called the economic miracle, used up the unemployed and the refugees from the East. "
             "Firms that wanted to expand had to look abroad."),
            ("eu_coldwar", "source_analysis",
             "Migration to Britain and France in the same decades differed from the West German case mainly because",
             "many of the newcomers came from colonies or former colonies",
             [("nearly all the newcomers were refugees from Communist eastern Europe",
               "Some were, after the Hungarian rising of 1956 for example, but far more came from overseas or southern "
               "Europe."),
              ("the newcomers were barred by law from working in factories",
               "Industry and public services such as transport and hospitals recruited them."),
              ("their governments took no part in recruiting workers abroad",
               "France signed agreements with Italy in 1946 and with Spain in 1963, among others. London Transport hired "
               "in Barbados from 1956 with the help of the government there.")],
             "People came to Britain from the Caribbean and South Asia and to France from North Africa, often with a legal "
             "right to enter that rested on imperial ties. West Germany had no such empire and used contracts."),
        ],
    },
    {
        "id": "births-falling", "difficulty": "easy",
        "source": figure(line_graph(
            "Total fertility rate (births per woman) in three countries, 1960 to 2000. A rate of about 2.1 keeps a "
            "population steady without migration. Source: World Bank.",
            "Year", "Births", (1960, 2000, 10), (0, 3.5, 0.5),
            [("France", [(1960, 2.85), (1970, 2.55), (1980, 1.85), (1990, 1.77), (2000, 1.89)]),
             ("Italy", [(1960, 2.40), (1970, 2.38), (1980, 1.64), (1990, 1.33), (2000, 1.26)]),
             ("Poland", [(1960, 2.98), (1970, 2.20), (1980, 2.28), (1990, 2.06), (2000, 1.37)])])),
        "questions": [
            ("eu_coldwar", "causation",
             "Which change best helps to explain the trend shown for France and Italy between 1970 and 1990?",
             "Wider use of birth control and more women in paid work",
             [("New laws in western Europe limited each couple to one child",
               "No western European state had such a law. France paid families to have more children."),
              ("Food shortages returned after the long boom of the 1950s and 1960s",
               "There was no return of hunger in western Europe in these years."),
              ("The deaths of infants rose steeply as public hospitals closed",
               "Infant deaths fell, and the rate in the chart counts births in any case.")],
             "The pill and legal reform gave women more control over when to have children, and careers and education led many "
             "to marry later. The feminist movement of the 1960s and 1970s pressed for just these choices."),
            ("eu_coldwar", "causation",
             "Poland's rate fell by about a third between 1990 and 2000. Which development of that decade best helps to "
             "explain the fall?",
             "The change to a market economy, which brought job losses and less secure family support",
             [("The introduction of martial law, which broke up the Solidarity movement",
               "Martial law was declared in December 1981 and had been lifted by 1983."),
              ("The start of a Communist program of free nurseries and housing for young couples",
               "The Communists had lost power in 1989. Such support shrank after that."),
              ("The arrival of several million migrants from western Europe",
               "In these years Poland sent migrants west and received few.")],
             "Many state firms closed or cut jobs, and the services that they had provided were cut as well. Couples unsure "
             "of work and housing put off having children, and similar falls took place across eastern Europe."),
            ("eu_coldwar", "causation",
             "If the rates shown for 2000 continued, which problem would governments in these countries be most likely to face?",
             "Fewer workers to pay the pensions of more old people",
             [("Too few school places for a fast-growing number of children",
               "Fewer births mean fewer pupils. Some schools would close."),
              ("A rise in the share of young people that would drive up crime",
               "The share of young people falls when births stay below the level of replacement."),
              ("Pressure to win new colonies as an outlet for surplus population",
               "There would be no surplus, and European states had given up nearly all their colonies by then.")],
             "All three rates were below 2.1 in 2000. Small generations then have to support large retired ones, which is why "
             "low birth rates became tied to arguments over pensions and immigration."),
        ],
    },
]
