"""Why each written wrong answer in wrong_world.py is wrong.

The blocks have the shape of wrong_world's: for every development three notes on its wrong descriptions (d), three on
its wrong causes (c) and three on its wrong effects (e), in the same order as the wrong answers there. A note says what
is true instead, so that a student learns something from the option chosen.
"""
from __future__ import annotations

from .wrong_answers import history
from .wrong_world import WRONG

NOTES = {}

# 1 The Global Tapestry
NOTES.update(history("""
# the founding of the Delhi Sultanate
d: The rulers were Muslims of Turkic origin. Hindu princes were the ones they defeated | Shah Ismail founded a Shia state in Persia in 1501, almost three centuries later | The Mongols raided northern India several times, but the sultans of Delhi kept them out
c: The Mongols never held the plain of the Ganges, so no collapse of their rule could open it | The sultanate came from conquest by armies from outside, not from a peasant revolt | Arab traders had settled on the southern coast long before. They founded no state in the north
e: Most people in South Asia stayed Hindu under the sultans | The sultans came from the northwest and kept their ties with it. Nobles, soldiers and scholars went on arriving | The sultans welcomed scholars and soldiers from Central Asia and Persia

# the rise of the Mali Empire
d: This fits a Swahili city such as Kilwa, on the other side of Africa | European ships reached this coast in the 1400s, two centuries after Mali's rise | Mali lay south of the Sahara. Its wealth was gold and salt, not grain
c: The Portuguese came to the coast about two centuries later | Mali never conquered Morocco. Merchants from there came to trade | Mali was an inland state of West Africa and had no part in that sea trade
e: Timbuktu grew. Trade began to move toward the Atlantic only after 1450 | The rulers of Mali were Muslims | Farmers and fishers along the Niger fed the empire. Most people went on farming

# the founding of Tenochtitlan
d: That describes Cuzco, the Inca capital in South America | Tenochtitlan stood on an island in a highland lake, far from the sea | The builders were the Mexica, and the place was central Mexico
c: The Inca Empire grew a century later, in South America, and fell in the 1530s | The Spanish came almost two hundred years after the city was founded | The Maya lived far to the southeast and had no part in it
e: Conquered peoples owed tribute and had no equal rank | They conquered their neighbors and built an empire that lived on tribute | Mexico had no coinage. Tribute came as cloth, food, feathers and other goods

# the founding of the Ming dynasty
d: That was the Qing dynasty, which took Beijing in 1644 | The Ming brought the examinations back and made them the main road to office | That was the Yuan dynasty, which the Ming overthrew
c: The Manchu invaded in the 1600s and ended the Ming | The Mongols were driven out by rebels, and the Song had been gone for almost ninety years | Few European merchants came to China before the 1500s, and they chose no governments
e: That was the practice under the Yuan. The Ming turned to Chinese scholars | The first Ming emperor had been a Buddhist novice, but he governed by Confucian rules | The Ming ruled a united China until 1644

# the expansion of the Inca Empire
d: That describes the Mexica of Tenochtitlan, not the Inca | The Inca had no writing. They kept records on knotted cords and grew by conquest | That fits a league of the Maya in Yucatán, thousands of miles to the north
c: The Spanish arrived in 1532, about a century after the expansion began | The two empires were separated by thousands of miles and did not work together | Smallpox came from Europe in the 1520s and struck the Inca themselves
e: The Andes had no coins, and labor was the main thing the state took | Large markets were rare. The state moved goods through its storehouses | Conquered peoples came under Inca governors, and many were moved to other provinces

# the commercial growth of Song China
d: The Song were the first to have paper money issued by a government, and iron output grew | The silver of the Americas reached China after 1550, about three centuries later | Steam power, railroads and factories belong to the 1800s and after
c: Manila was founded in 1571, long after the Song had fallen | The Mongol conquest ended the Song. The growth came before it | The Portuguese reached China in the 1510s, more than two centuries after the Song
e: Cities such as Kaifeng and Hangzhou grew to around a million people | The new rice fed more people, and the population roughly doubled | Chinese, Arab and Indian ships carried the trade. European ships came in the 1500s

# the spread of Neo-Confucianism
d: Neo-Confucians answered Buddhism. They defended duty to family and state | That is close to Sikhism, which arose in the Punjab around 1500 | Neo-Confucians borrowed Buddhist and Daoist ideas, and Korea and Japan took up their teaching
c: The movement began under the Song, before the Mongols ruled China | Jesuits came to China at the end of the 1500s, centuries after it began | Confucian scholars ranked merchants low, and they were not writing for them
e: It taught that wives should obey husbands, so it did the opposite | Study of the classics became more important. The examinations were based on them | Korea's Joseon dynasty made it the basis of the state

# the growth of Great Zimbabwe
d: That fits Mali, on the other side of the continent | That fits Kilwa and other Swahili towns on the coast. Great Zimbabwe lay inland | Diamonds were first mined in southern Africa in the 1800s, and the Portuguese came after the city's best years
c: The Sahara lies thousands of miles to the north. The city's trade went east to the ocean | The Portuguese came around 1500, when the city was already shrinking | The Swahili cities were independent. They bought gold with goods from overseas
e: The city supplied the coast with gold, so the two were linked | No caravan route joined this region to the Sahara | Muslim merchants lived on the coast, but the people of the interior kept their own religions

# the development of feudalism in Europe
d: Kings had little tax income then. They paid with land because they lacked salaries | Charters freed towns from lords. That was a way out of the feudal order | Most peasants held land from a lord and owed him work or rent
c: Trade and towns weakened the system. They came after it had begun | Paid armies replaced vassals later, as kings grew stronger | The plague came in the 1300s and helped to break up serfdom
e: Paid officials spread later. Under feudalism lords ruled their own lands | Towns were growing, but land and armies were in the hands of nobles | No emperor united Europe. The Holy Roman Emperor had trouble ruling even Germany

# the rise of the Sufi orders
d: Legal scholars had another role. Many of them distrusted the Sufis | That is the Bhakti movement, which Sufis met in India | Sufis were teachers and mystics. They won followers by example, not by governing
c: Sufism grew from the wish for a closer bond with God, not from a caliph's order | Trade among Muslim lands was growing, and Sufis traveled along the same routes | Printing spread in the Muslim world only in the 1700s and 1800s
e: By 1450 Islam had reached West Africa, India and the islands of Southeast Asia | Sufis often let converts keep local customs, and that helped Islam to spread | Sufi teachers are one of the main reasons that conversion went forward there
"""))

# 2 Networks of Exchange
NOTES.update(history("""
# the unification of the Mongols under Chinggis Khan
d: Chinggis Khan came from the steppe. Walls were built to keep out people like his | That fits Osman and the early Ottomans, about a century later | That fits the first Muslim leaders of the 600s
c: The steppe had few cities, and no Chinese merchants paid for his wars | The Mongols ended the caliphate in 1258. It had not fallen before their rise | They won their first victories with horsemen and bows and took up gunpowder later
e: They stayed herders and horsemen for generations | It was the Mongols who conquered China | Trade across Asia grew once the wars were over

# the Mongol sack of Baghdad
d: The Ottomans took Constantinople in 1453 | Crusaders never reached Baghdad. It was Hülegü's Mongols who took it | The Song capital, Hangzhou, surrendered in 1276 and was not destroyed. This was a city in Iraq
c: The crusaders held ports on the coast of Syria and had no part in the attack | The Ottomans were not yet a power in 1258 | Some Christians hoped for a Mongol alliance, but the Mongols came to conquer for themselves
e: They ruled Iran and Iraq from cities in Azerbaijan such as Tabriz | The caliph was put to death. A line of caliphs without power lived on in Cairo | Constantinople fell to the Ottomans two centuries later

# the travels of Marco Polo
d: That was Ibn Battuta, who set out in 1325 | The sea route around Africa was first sailed in 1498, by Vasco da Gama | That fits Zheng He, whose voyages began in 1405
c: No one sailed around Africa to Asia until 1498 | Constantinople fell in 1453, long after Polo had died | Jerusalem was taken in 1099 and lost again. It did not open the way to China
e: Trade went on, and his book made Europeans more curious about Asia | Venice lived from the eastern trade for two more centuries | Goods still went by land and by the Indian Ocean. Europeans had no sea route of their own

# the pilgrimage of Mansa Musa
d: That is close to Askia Muhammad of Songhai, who made the pilgrimage in the 1490s | He brought gold with him, so much that its price fell in Cairo | That was Ibn Battuta, who came to Mali in 1352, after Mansa Musa's death
c: Morocco did not attack the region until 1591, and its target was Songhai | The Portuguese reached West Africa in the 1400s | No famine drove him out. He traveled in splendor and came home
e: Egypt never held Mali's mines, which lay across the desert | He brought scholars back with him, and Timbuktu drew more of them | The Catalan Atlas of 1375 shows him on his throne, holding a piece of gold

# the travels of Ibn Battuta
d: That was Marco Polo, who served Kublai Khan | He traveled mainly in Muslim lands. He spent little time in Christian Europe | That fits Xuanzang, a Chinese monk of the 600s
c: Most of his route lay in Muslim lands, where he was welcome as a scholar | Books were copied by hand in the Muslim world then | The Mongols never came near Morocco. It was the Muslim world that made his journeys possible
e: Morocco attacked the Niger region in 1591, for its gold and not because of a book | He found the same law, prayers and schools from Africa to Asia | Europeans found the sea route in 1498, and his book was unknown to them

# the spread of the Black Death
d: That is what followed the voyages of Columbus. This was plague, in the 1300s | It went far inland and reached even Scandinavia and Russia | Northern Europe had a great famine from 1315, but it killed fewer people, and this was a disease
c: Trade was busy. That is how the disease could travel so far | Europeans crossed to the Americas after 1492 | Factory towns belong to the 1800s
e: So many people had died that workers were scarce, not plentiful | It took more than a century for the population to recover | Trade across Asia shrank as the Mongol states broke up

# the voyages of Zheng He
d: That was Vasco da Gama's route, about ninety years later | The fleets sailed in the Indian Ocean. There is no evidence that they crossed the Pacific | Kublai Khan sent those fleets in 1274 and 1281
c: The court paid for the voyages. Merchants were not looking for western Europe | Silver from the Americas reached China only after 1550 | Japanese pirates raided the coast, but the fleets sailed the other way, to the west
e: The fleets brought gifts and envoys home and left no colonies | The court let the great ships rot, and the navy shrank | Portuguese ships entered the Indian Ocean freely in 1498

# the growth of Indian Ocean trade
d: That is the trade across the Sahara | That is the Mediterranean, where galleys were common | Steamships came in the 1800s. These ships had sails
c: That explains the trade across the Sahara, not a trade by sea | No single empire controlled the ocean. Many ports shared the trade | Ships used the monsoon winds for centuries before steam
e: Timbuktu lay on another network and was growing in the same years | Ships carried timber, rice and cloth as well as luxuries | Trade was shared among many states and many merchants

# the expansion of trans-Saharan trade
d: That is the Indian Ocean trade | That is the trade of the Silk Roads | Canoes did carry goods on the Niger, but the river does not cross the Sahara
c: Those belong to sea trade. In the desert the camel mattered | Portuguese ships drew trade away from the desert, and they came later | The horse collar helped farmers in Europe to plow
e: Taxes on trade made Ghana, Mali and Songhai rich | They took up Islam, the religion of the merchants from the north | Mali's power stayed south of the desert

# the spread of gunpowder and paper westward
d: Both were invented in China and went west | Paper had reached the Islamic world by the 700s, and guns were in use in Europe by the 1300s | Indian numerals went west, to the Islamic world and then to Europe
c: Both had reached the Islamic world and Europe before Zheng He sailed | That route opened in 1498. Europe had paper and guns by then | Missionaries came in the late 1500s, when Europe already had both
e: China went on using and improving both | Guns ended the advantage that horsemen had long had | Cannon could break the high walls that had protected castles
"""))

# 3 Empires Expand
NOTES.update(history("""
# the Ottoman conquest of Constantinople
d: Crusaders did take the city in 1204, but this was the conquest of 1453 | That was in 1517, more than sixty years later | That was Baghdad in 1258
c: The Safavid Empire was founded in 1501, after the city had fallen | Some Venetians helped to defend the city. They did not block it | The Mongols never destroyed it. The empire had shrunk over centuries
e: The last emperor died in the fighting, and the empire ended | They went on to conquer most of the Balkans | The sultan let Christians and Jews stay and brought settlers in

# the rise of the Songhai Empire
d: Mansa Musa ruled Mali, the state that Songhai later replaced | That was the Moroccan attack of 1591, which ended Songhai's power | Sunni Ali ruled on the Niger in West Africa, far from Kilwa
c: The Portuguese traded on the coast, far from Songhai's cities on the Niger | Morocco invaded in 1591, and that brought Songhai down | Songhai grew rich from the gold trade, which was still strong
e: Askia Muhammad supported Islam and the scholars of Timbuktu | It never crossed the Sahara with an army. Morocco later attacked it | Mali lost both cities and shrank

# the founding of the Safavid Empire
d: Its faith was Shia. The Sunni power next door was the Ottoman Empire | That fits the Mughals under Akbar | That was the Ottoman dynasty
c: The Ottomans fought the Safavids. They never shared Persia out with the Mughals | The Mughal Empire was founded in 1526, a quarter century later | The Portuguese took Hormuz a few years after 1501 and were no friends of the shah
e: The opposite: the two states had different forms of Islam and fought often | Persia stayed independent, though the two empires fought over Kandahar | The Ottomans stayed Sunni, and the two went to war

# the founding of the Mughal Empire
d: Babur won in India, against the sultan of Delhi, and his advantage was guns. The elephants were on the other side | Akbar died in 1605, and the company did not challenge the Mughals for another century and a half | That was in 1206. Babur ended that sultanate
c: Some nobles who disliked the sultan invited Babur. The sultan fought him and was killed | The Safavids were strong in these years and even helped Babur for a time | Sikhism was a small new faith then and did not decide who ruled Delhi
e: It was the other way around: Muslim emperors ruled mostly Hindu subjects | The empire joined much of India under one rule for more than a century | Islam grew stronger there under Mughal rule

# the crowning of Ivan IV as tsar
d: Moscow had thrown off the khan's rule by 1480 | That was Peter the Great, who founded St. Petersburg in 1703 | Poles held Moscow for a short time after 1610, long after Ivan's crowning
c: The khans had once chosen among Russian princes, but their power was gone | The Ottomans were rivals of Moscow, not allies | Russia stayed Orthodox. Moscow even called itself a new Rome
e: Russians and Cossacks began to move into Siberia in the 1580s | The Ottomans fought Russia many times later on but never conquered it | Ivan used terror to break the power of the great nobles, the boyars

# the founding of the Tokugawa shogunate
d: The Tokugawa limited foreign trade. Opening to the West came in the 1850s and after | That is close to what happened in 1868, when this shogunate ended | The Tokugawa ruled Japan. Korea had its own king
c: American ships came in 1853 and helped to bring the shogunate down | The emperor stayed in Kyoto with little power until 1868 | The Mongols came in the 1200s and were beaten
e: The civil wars came before 1603. Peace followed | Japan built an overseas empire only after 1895 | From the 1630s only a few foreign traders were let in

# the Qing conquest of China
d: That was the Yuan dynasty of the 1200s, under Kublai Khan | The Manchu forced Korea to pay tribute but let its dynasty rule on | That was in 1368. The Ming were the dynasty that fell in 1644
c: Japanese pirates had raided in the 1500s, but they did not bring down the Ming | Europeans were few and weak in China then. Such demands came in the 1800s | The Mongols had lost China in 1368 and did not get it back
e: The Manchu ruled from Beijing for more than 250 years, until 1912 | The Qing added Mongolia, Tibet and Xinjiang | China had no constitution or parliament until the 1900s

# the use of the devshirme system
d: Those landholders were the zamindars of Mughal India | The boys came from Christian families, not Muslim ones | The Safavids did use such soldiers, called ghulams, but this system was Ottoman
c: It was the reverse. The sultan wanted men who had no great family behind them | It took boys away from the land, so it could not cure a shortage of farmers | Villages feared the levy. It was forced on them
e: The system weakened the old Turkish nobles, since slaves of the sultan got the posts | They were foot soldiers with guns, taken as boys from the Balkans | Boys from Christian villages rose to the highest offices, after they became Muslims

# the collection of taxes through zamindars
d: That is closer to the devshirme of the Ottomans | The Mughals had such officials too, but zamindars were local men with land of their own | The British did this in Bengal after 1765, when Mughal power was fading
c: Many zamindars were Hindus, and the emperor worked with them | Silver was coming in from trade, and shortage was not the reason | Peasants had little say in how they were taxed
e: Peasants paid a large share of the harvest | They grew stronger, because the empire needed them | Local landholders stayed in place and even outlived the empire
"""))

# 3 Rulers & Belief Systems
NOTES.update(history("""
# the Battle of Chaldiran
d: The Safavid cavalry charged into cannon and muskets and lost | Constantinople had fallen in 1453. Chaldiran was fought in 1514 against the Safavids | That was Panipat in 1526
c: The Ottomans fought the Habsburgs too, but this battle was against Persia | The spice trade was not the issue. The two fought over land and religion in eastern Anatolia | There was no Mughal emperor until 1526
e: They kept their faith and most of Persia | The Ottomans won the battle and kept Anatolia | They stayed enemies, and neither one ruled northern India

# the Protestant Reformation
d: Luther attacked the sale of indulgences, and Western Christianity split | Calvin led a Protestant church of his own. The eastern and western churches stayed apart | That split came in 1054, between Rome and Constantinople
c: The council met in 1545 as an answer to the Reformation | Charles V was Catholic and tried to stop Luther | The Church printed a great deal. The press spread the ideas of both sides
e: Large parts of northern Europe rejected the pope | Several Protestant churches arose, and many lands stayed Catholic | Such wars went on until 1648, and the churches stayed divided

# the Council of Trent
d: This council was Catholic. Protestants wrote their own statements | It rejected Luther's teaching that faith alone saves | Rulers did that at Augsburg in 1555 and in Westphalia in 1648
c: Rulers worried about the Ottomans, but the council dealt with doctrine and abuses | That was the business of the Council of Constance, more than a century before | Such quarrels went on, but it was Protestant teaching that the council had to answer
e: It confirmed Catholic teaching point by point | Jesuits and others went to Asia and the Americas in greater numbers | The council made the differences clearer, and the split became permanent

# the reign of Akbar
d: That was Aurangzeb, his great-grandson, in the later 1600s | That was Babur, his grandfather, in 1526 | That was Shah Abbas of Persia
c: European traders were few in India then and had to ask for favors | He let people keep their own faiths and studied several himself | No such invasion came. His policy was about ruling the people he had
e: That happened in the 1700s, after Aurangzeb | Hindu Rajputs led some of his armies and held high office | The Safavids never took Delhi, and Akbar's capitals were in the north

# the building of the Taj Mahal
d: That is the Süleymaniye Mosque. The Taj Mahal is a tomb in India | The Taj Mahal is a tomb. Shah Jahan did build a fort in Delhi, but that is another building | That is Versailles
c: Shah Jahan built it as a tomb for his wife Mumtaz Mahal | The Mughals paid no tribute to Persia | Markets grew up around it, but it was built as a tomb
e: Mughal emperors went on building mosques, forts and gardens | The style joined Persian, Islamic and Indian forms | Shah Jahan moved his capital to Delhi, not to Persia

# the personal rule of Louis XIV
d: That was William III in England after 1688 | That was Louis XVI, in 1789 and 1791 | That was Peter the Great
c: The Estates-General did not meet at all between 1614 and 1789 | In England a king had been beheaded in 1649. Louis wanted no such parliament | The parlements were royal law courts, and the pope had no power over them
e: Nobles had to live at court and seek the king's favor | That came with the Revolution, more than a century later | Officials sent by the king took over more of the work in the provinces

# the westernizing reforms of Peter the Great
d: The serfs were freed in 1861, by Alexander II | Peter brought in western experts and sent Russians abroad | That fits Meiji Japan, after 1868
c: Mongol rule had ended about two centuries before him | Napoleon invaded in 1812, long after Peter's death | Church leaders disliked the changes, and he put the Church under state control
e: Russia took a larger part in Europe than before | Nobles had to serve the state and even shave their beards | He won land on the Baltic and built his new capital there

# the rise of Sikhism
d: That is Islam, in the 600s | That fits some Bhakti groups. Sikhs formed a faith of their own | Guru Nanak taught people to live and work in the world, not to leave it
c: Christian missionaries came to the Punjab in the 1800s | There was no ban on Hinduism, and Guru Nanak began to teach before the Mughals came | That sea trade had nothing to do with the inland Punjab
e: Most people stayed Hindu or Muslim. Sikhs became a third community | Buddhism had almost disappeared from northern India and did not return | Sikhs rejected caste in their own worship, but it went on elsewhere

# the use of the divine right of kings
d: That is the idea of John Locke, which was used against such kings | England's Parliament did this in 1688. Divine right denied that it could | That is the Mandate of Heaven. European kings said that no one on earth could judge them
c: Poland elected its kings. Where kings claimed divine right, sons followed fathers | Those arguments came later and attacked the doctrine | The Revolution came afterward and rejected the claim
e: France got a constitution only in 1791, against the king's will | These kings called assemblies as seldom as they could | Kings used the claim to control the Church in their own lands
"""))

# 4 Exploration & the Columbian Exchange
NOTES.update(history("""
# the first voyage of Columbus
d: That fits Bartolomeu Dias and Vasco da Gama, who sailed for Portugal | That was Magellan's fleet, thirty years later | That was John Cabot in 1497
c: He was looking for trade and gold in Asia, not for farmland | Norse voyages were not known to him as a source of riches | That war had ended in 1479. The aim was Asia
e: The Americas lay in the way. Spanish silver later reached China by crossing the Pacific | Portugal went on and reached India in 1498 | Other countries sent ships west within a few years

# the Treaty of Tordesillas
d: The line ran through the Atlantic. Another treaty, in 1529, dealt with Asia | The Mississippi became a border between colonies in 1763 | Both went on trading in captives for centuries
c: Those attacks came later, once the treasure fleets were sailing | The pope had approved Spanish claims. He did not try to stop them | Spain met the Aztecs in 1519, twenty-five years later
e: It was the other way around | France and England ignored the treaty and sent their own ships | Only two kingdoms were given shares

# the voyage of Vasco da Gama
d: That was Columbus in 1492 | That was Cabral in 1500, on his way to India | Those were the fleets of Zheng He, which had ended in the 1430s
c: The Aztec Empire fell in 1521, more than twenty years later | The Ottomans taxed the old routes. Portugal wanted a way around them | The Portuguese had no contact with Chinese sailors until they were in Asia
e: The Mughal Empire was founded in 1526, and Portugal held only ports on its edge | Venice feared for its trade, because pepper could now come by sea | Portugal held ports on the coast and a few posts inland

# the expedition of Magellan
d: Portuguese ships had rounded Africa in 1488 and 1498, but this fleet was Spanish and went around the world | Columbus had crossed the Atlantic for Spain in 1492 | That was Francis Drake, almost sixty years later
c: Portugal had been doing that for a century, by another route | English captains looked for that passage later, in the north | The Inca were conquered in the 1530s, by soldiers who came from Panama
e: The voyage showed how wide the Pacific is. Asia lies very far beyond the Americas | Portugal kept the larger share of that trade | Spain claimed the islands, where Magellan was killed

# the Spanish conquest of the Aztec Empire
d: That was the conquest of Peru, eleven years later | Tikal had been abandoned centuries before | Columbus had taken Hispaniola in the 1490s
c: The city held out for almost three months | There were only about a thousand Spaniards. Their Native allies made up the numbers | The city was full of people. Smallpox, not drought, weakened it
e: Portugal began to settle Brazil in the 1530s, for reasons of its own | Some nobles kept local posts, but Spaniards ruled | Mexico became the center of Spanish power in North America

# the Spanish conquest of the Inca Empire
d: Cortés did that in Mexico, about ten years before | The Spanish fought in Yucatán for many years. Pizarro went to the Andes | That was going on in the same years, on the other side of the continent
c: The Aztec Empire had been destroyed in 1521 | The Inca had thousands of miles of roads and runners. The Spanish used the roads too | The Portuguese were on the coast of Brazil and did not cross the continent
e: West African gold went to Portugal and to the traders of the Sahara | The mines were in Spanish hands | The Spanish forced Native workers into the mines

# the opening of the Potosí mines
d: Gold was found in Brazil in the 1690s | Sugar was grown on the islands, but Potosí is a mountain of silver ore in the Andes | That fits Zacatecas in Mexico. This mountain was in the Andes, and its workers were drafted
c: Those mines were opened at about the same time and were still rich | China wanted silver badly, but its merchants bought it at Manila. They did not open the mines | Most of the miners were Native Andeans, sent under the mita
e: The flow of silver made trade grow | Much of it ended up in China, through Europe and Manila | Prices rose for a century. Historians call it the price revolution

# the Manila galleon trade
d: That was the Portuguese route around the Cape, not a trade across the Pacific | Silver did cross the Atlantic, but the galleons sailed the Pacific, for Chinese goods | Dutch ships traded inside Asia. They did not connect it with Mexico
c: Spain never had a base in Korea | Goa was Portuguese and lay on the Indian Ocean | Spain held no Chinese port. Chinese merchants came to Manila
e: The galleons sailed for 250 years, until 1815 | China took in all the silver it could get | Fleets went on crossing the Atlantic each year

# the Columbian Exchange
d: That is the trade of the Silk Roads | That is the Atlantic trade in people and goods. This exchange was of living things | Those inventions had gone west before 1492
c: Those roads joined Asia and Europe, not the Americas | The Ming fleets never reached the Americas | Norse settlers were few, and their contact with North America left no lasting exchange
e: It was the other way around. The Native peoples of the Americas had no immunity | Wheat and cattle did well there, and the new crops fed more people in Europe and Asia | Diseases such as smallpox killed a very large part of the population

# the development of the caravel
d: That was a galleon, a much larger ship | That was a Chinese ship. The caravel was Portuguese | Galleys were rowed and unsafe on the open Atlantic
c: The caravel was in use before the Portuguese reached the Indian Ocean | Steam engines were put into ships in the 1800s | That company was founded in 1602. Its cargo ships were of another kind
e: A Venetian or two sailed for Portugal, but the voyages were Portuguese | The Atlantic was where the new ship was most useful | Chinese fleets sailed west in the early 1400s, but not to Europe
"""))

# 4 Colonial Economies & Societies
NOTES.update(history("""
# the founding of the British East India Company
d: Private investors paid. The crown only gave a charter | The Dutch company was founded in 1602 | That was the Virginia Company of 1606
c: The first aim was trade. Conquest began about 150 years later | The charter gave one company the right to this trade. It was not a ban | The merchants asked the emperor for permission, not the other way around
e: The emperor allowed it to open trading posts | The crown took over India in 1858, more than two centuries later | Asia stayed its business to the end

# the founding of the Dutch East India Company
d: It sold shares to the public and had its own soldiers and warships | That was the English company of 1600 | That fits the Dutch West India Company, founded in 1621
c: The Dutch were at war with Spain | The Dutch attacked Portuguese ports overseas but did not conquer Portugal | Amsterdam was one of the richest markets for silver in Europe
e: The Dutch drove them out of most of the islands | They held a fort on Taiwan for some years but never the ports of southern China | The company traded there for almost two centuries

# the closing of Japan to most foreigners
d: That was China, two centuries before | The government forbade Japanese to travel abroad | That came in 1868, and it ended this policy
c: Japan had silver and copper that Europeans wanted | The Dutch were the one European people allowed to stay, and there was no such war | The shogun himself gave the orders. The emperor had little power
e: Only Nagasaki stayed open to them, and only for the Dutch | Spain held Manila but never ruled Japan. Its ships were banned | Chinese and Korean trade went on under strict control

# the Pueblo Revolt
d: That was in Peru, a hundred years later | The Spanish came back in 1692 | That fits Palmares, a Maroon settlement in Brazil
c: The Pueblo had no help from the French | Spain had no such plan and sent soldiers to retake the province | Many towns joined together under Po'pay. Shared anger at Spain united them
e: Spain returned after about twelve years | Spain gave up the encomienda there and was less strict about religion | They stayed in their towns, where many of their descendants live now

# the encomienda system
d: It gave a settler the labor and tribute of people. It gave no title to their land | That is closer to paid labor drafts of later times. Under encomienda, labor was owed | Enslaved Africans were bought. The encomienda used Native people
c: Priests such as Las Casas attacked it | Land was plentiful. Workers were what settlers wanted | Native leaders did not ask for it. It came with conquest
e: Overwork, hunger and disease cut their numbers | The system was made of such demands | Settlers were the ones who gained from it

# the Atlantic slave trade
d: Far fewer came that way, and under contracts for some years | That trade existed too, but it went north across the desert | They were taken by force, in chains
c: They were wanted for work in the fields, not as soldiers in Europe | The large silver mines were in the Americas | No African ruler founded a colony there. Captives were sold to Europeans
e: It was the other way around. Africa lost millions of people | Some rulers sold captives and others resisted, and the trade grew to millions | The trade grew and was largest in the 1700s

# the growth of sugar plantations
d: Sugar cane does not grow in New England, and these were not small farms | The workers were enslaved, not paid | That fits the 1800s and another crop
c: Demand kept rising, as sugar went into tea, coffee and cakes | The buyers were Europeans, and sugar cane came from Asia | The islands are hot and wet, and the soil was good. That is why they were chosen
e: Large estates pushed small farmers out | Most Native people of the islands had already died | Sugar became cheaper and turned into an everyday food

# the policy of mercantilism
d: That is the free trade of Adam Smith, who attacked mercantilism | That fits the Soviet Union in the 1900s | They wanted to export more than they imported and kept a tight hold on their colonies
c: That idea came later and took the place of mercantilism | Smith wrote in 1776, against this policy | That was the view of some French thinkers of the 1700s, who opposed mercantilism
e: Laws made colonies trade mainly with the home country | Raw materials were just what the home country wanted from them | They tried to keep foreign goods out

# the casta system
d: Ancestry came first, though money could help a family to rise | Taxes, offices and rights depended on the group | That is the caste system of India
c: Such marriages were allowed and common, and that is how mixed groups arose | Many enslaved Africans lived there, and their descendants were part of the system | Church registers wrote down a person's rank at baptism
e: People born in Spain held them | The highest offices went to people born in Spain | Mixed marriages went on, and the number of people of mixed descent grew

# the formation of Maroon communities
d: Maroons were Africans and their children who had fled slavery | Maroons had freed themselves and hid far from the ports | Those were missions. Maroons lived beyond the reach of priests and soldiers
c: Slavery had no fixed end. People escaped because it was for life | Governments tried to destroy the settlements | Most of these communities formed while the trade was at its height
e: Some lasted for generations, and a few still exist | Slavery went on in Jamaica for about a century after the treaties | They stayed in the hills and forests of the Americas
"""))

# 5 Political Revolutions & Nationalism
NOTES.update(history("""
# the American Declaration of Independence
d: By 1776 the colonists wanted to leave the empire, not to sit in its Parliament | That was Haiti in 1804, and the formerly enslaved led it | Venezuela was the first of them, in 1811, thirty-five years later
c: The colonists had come to reject monarchy. They complained of taxes and laws made in London | Britain had no such plan. In 1775 one governor offered freedom to those who joined the king's army | Britain fought for years to keep them
e: A republic was founded, and it encouraged others | Britain kept Canada and its islands and later gained India | The states stayed independent and won recognition in 1783

# the French Revolution
d: It went the other way. Monarchy and privilege were attacked | That was the Glorious Revolution in England in 1688 | Napoleon proclaimed an empire in 1804, but no foreign army had ruled France before 1789
c: War had emptied the treasury, and aid to the American rebels made it worse | Austria and Prussia went to war with France in 1792, after the Revolution had begun | He did call it, in 1789, and that opened the way
e: Kings feared that the ideas would spread | Those were the ideas that the Revolution attacked | Kings returned in 1815, but the old privileges did not

# the Haitian Revolution
d: The leaders were not creole landowners. The colony was French and the rebels had been enslaved | That fits Jamaica in 1831. This rising was in a French colony and succeeded | Its planters fled or were killed, and no such vote was taken
c: Slavery there was among the harshest anywhere, on large sugar estates | The planters fought to keep slavery | Factories did not cause it. News of liberty and equality from Paris did
e: France tried in 1802 and lost | Slavery ended for good, and the new constitution forbade it | The United States did not even recognize Haiti until 1862

# the independence wars of Simón Bolívar
d: That was the Haitian Revolution | Mexico drove out French troops in 1867, under Juárez | They fought to end Spanish rule
c: Creoles resented these officials, who held the best posts | Napoleon's invasion of Spain in 1808 opened the way. Portugal did not invade Venezuela | The wars were led by creoles who wanted republics
e: Bolívar hoped for this, but Gran Colombia broke up around 1830 | Spain lost all of its colonies on the mainland | Republics followed in most of the region. Brazil kept a monarch, but it had been Portuguese

# the British abolition of slavery
d: That was the law of 1807. In 1833 slavery itself was ended | That was the Reform Act of 1832 | That was France, fifteen years later
c: Planters fought against abolition and were paid for their losses | Britain was a Protestant country, and no pope made its laws | That war began in 1861, a generation after Britain's law
e: It was ended there by 1838 | Britain pressed other countries to follow, and its navy stopped slave ships | Britain had banned that trade in 1807 and kept the ban

# the unification of Italy
d: That was Germany in 1871 | Foreign rule came before 1861. Unification ended most of it | The pope lost almost all of his lands
c: The pope opposed a united Italy | Austria ruled parts of the north and had to be driven out | That congress had divided Italy again in 1815
e: The kingdom held together and gained Venice and Rome | That was Germany, ten years later | The pope lost nearly all of his lands, down to the Vatican

# the unification of Germany
d: Prussia did it, and by war. Austria was left out | That was Italy | Prussia won its wars, against Denmark, Austria and France
c: Prussia's king and Bismarck led from above. Workers did not take Berlin | Austria was beaten in 1866 and pushed out of German affairs | Neither one arranged it. Bismarck was careful to keep them neutral
e: France lost the war of 1870 and two provinces | The old balance was upset by a new power in the middle of the continent | Austria stayed a separate empire outside the new one

# the Enlightenment
d: That is Romanticism, which was partly an answer to the Enlightenment | That is the Renaissance | Its thinkers questioned both and wished to test every claim by reason
c: Science was admired, and its methods were the model | Those factories came mostly afterward. The movement began in the late 1600s | That was in 1453, about 250 years too early. It fed the Renaissance
e: Those were the ideas it attacked | Some kings used its ideas to strengthen their own rule, and none gave up a throne for them | Science gained in standing, and governments founded academies for it

# the rise of nationalism
d: That was the older view, which nationalism replaced | That is the teaching of Marx | Nationalists wanted a state for each nation
c: Latin was giving way to the languages of each people | The congress ignored such movements and put the old rulers back | The Church had no such plan and mostly supported the old rulers
e: Poles, Hungarians, Serbs and others asked for their own states | The Austrian and Ottoman empires were weakened by it | Borders mattered more, and wars were fought over them

# the spread of liberalism
d: That is socialism or communism | That was the program of conservatives | That is anarchism. Liberals wanted a government limited by law
c: The landed nobles had the most to lose from it | Liberalism grew up against those teachings | That was the aim of socialists. Liberals came mostly from the middle class
e: Several monarchs had to accept constitutions and share power with parliaments | More countries had parliaments by the end of the century than before | It was the middle class that gained the vote first
"""))

# 5 The Industrial Revolution
NOTES.update(history("""
# James Watt's improved steam engine
d: That was Arkwright's water frame. Watt's engine freed mills from the river | That was the Bessemer process of the 1850s | Locomotives came later and built on engines like Watt's
c: Steamships came later, and Britain was short of timber, not rich in it | Engines pumped mines first. Workers were not in short supply, and the trade ended in 1807 | Watt worked in Scotland and England with private backers
e: Mills could now move away from the streams | Coal became more valuable, since the engines burned it | Machines drove hand weavers out of work

# the opening of the Liverpool and Manchester Railway
d: This was a railway. Canals used horses to pull the boats | That was the American line finished in 1869 | That opened in London in 1863
c: It was built for cotton, goods and passengers | The trade was growing, and merchants complained that the canals charged too much | The government had no such plan. Private investors paid for the line
e: Railways soon took most of the traffic from canals | Belgium, France, Germany and the United States were building lines within a few years | Rail made transport cheaper and faster than canals and carts

# the Tanzimat reforms
d: That was the Self-Strengthening Movement in China | Atatürk did that in the 1920s | That was Meiji Japan
c: The sultan had destroyed the Janissaries in 1826 because they blocked reform | Oil mattered there only in the 1900s | Russia usually won these wars, and the losses showed the need for reform
e: The empire went on losing land | Religious leaders and others resisted, and revolts went on in the Balkans | The sultans ruled until 1922. The republic came the next year

# the publication of The Communist Manifesto
d: That was The Wealth of Nations in 1776 | They called on workers to overthrow the owners | Owen did that at New Lanark. Marx thought such plans were dreams
c: Wages were low and the hours long | Unions were weak or banned in 1848 | Industry in Germany was just beginning to grow
e: Socialist parties grew large by 1900 | Few owners did so. Workers gained more from unions and from the vote | Private business remained the rule there

# the Self-Strengthening Movement
d: That was tried in 1898 and after 1901. These officials wanted to keep Confucian values | That was Meiji Japan in the same years | That was the Taiping Rebellion, which had just been put down
c: China lost to Japan in 1895, and that showed that the movement had failed | The Boxers came in 1900, after the movement had failed | The Qing fell in 1912, half a century later
e: Japan won that war and gained influence in Korea | Changes were limited to arsenals, ships and some schools | Foreigners ran the customs service, and more ports were opened

# the Meiji Restoration
d: That was the Tokugawa policy of the 1630s | China did that in 1905. The Meiji leaders ruled Japan | The samurai lost their privileges, and Western technology was welcomed
c: It was American ships that came in 1853, and the Qing fell only in 1912 | The shoguns had banned Christianity since the early 1600s | That war came in 1894, after Japan had modernized
e: Japan stayed independent and later became an empire itself | By 1900 it had railroads, steel and a modern army | Trade with the West grew quickly

# the start of industrialization in Britain
d: It went the other way, from cottages to mills | Britain itself made far more iron than before | Farms became larger as common land was fenced in
c: It had both, and a large overseas trade | The first machines were British, and the law tried to stop their export | The population was growing quickly, which gave the mills workers and buyers
e: People moved into the cities. By 1891 more than half of England and Wales lived in cities of 20,000 or more | Factory owners and merchants gained influence at the nobles' expense | It roughly tripled during the 1800s

# the rise of the factory system
d: That was the older system of work at home, which factories replaced | That is the world of craftsmen before the factory | That is farm labor
c: Cheap tools were what let people work at home. Big machines drew them into mills | There were no such laws. Work moved out of the home because machines were too big for it | Factories needed plenty of both, and Britain had them
e: The clock and the overseer set the pace | Gains came slowly, after unions and laws | Children worked in the mills until laws limited it

# the growth of labor unions
d: That describes owners. Unions were formed by workers | Those were the Luddites, who had no union | Unions were independent, and governments often banned them
c: Workers organized because pay was low and the work was dangerous | Employers mostly tried to stop unions and dismissed their leaders | Industry was growing quickly and put many workers under one roof
e: Limits were passed in many countries | Child labor was slowly cut back by law | Strikes became more common, because unions could organize them

# the second industrial revolution
d: That was the first Industrial Revolution | That is often called the digital revolution | Steel, chemicals and electricity were new then
c: Both were mined in greater amounts than ever | German universities led the world in chemistry | Railways were growing and bought much of the new steel
e: Britain's lead shrank as the other two built newer and larger works | Both had plenty of both, and by 1889 the United States made more steel than Britain | China had little modern industry, and Russia was still behind
"""))

# 6 Imperialism
NOTES.update(history("""
# the First Opium War
d: China lost, and the quarrel was over imports of opium | That was the Second Opium War, in 1860 | That was the war of 1894 and 1895
c: Britain bought huge amounts of tea. Paying for it was the problem | Missions were not the cause. Lin Zexu's seizure of opium at Canton was | China never attacked British India. The war was fought on China's coast
e: More merchants came, to five open ports | The trade in opium went on growing | China was the side that had to give way

# the Indian Rebellion
d: The Indian National Congress was founded in 1885 | Rebel soldiers took the old Mughal emperor as their leader, against Britain | That was in 1930
c: Rumors that new cartridges were greased with cow and pig fat angered Hindus and Muslims | Bengal was partitioned in 1905, almost fifty years later | The emperor had little power, and the soldiers came to him after they had rebelled
e: The company lost its power in 1858 | India became independent ninety years later, in 1947 | He was sent into exile, and the Mughal line ended

# the opening of the Suez Canal
d: That is the Panama Canal, opened in 1914 | That was Cecil Rhodes's dream, and it was never finished | Those seas are joined by natural straits at Istanbul
c: The canal carries salt water and ships, not water for farms | The canal shortens the way to Asia | The route around Africa was open but thousands of miles longer
e: Britain ruled India and guarded the new route to it | Egypt fell into debt and was occupied by Britain | Ships took the shorter way through the canal

# the Berlin Conference
d: They agreed on how to claim more land there | No African ruler was invited. Europeans talked only to one another | That was the Congress of Vienna in 1815
c: Africans had not asked for the meeting | Oil was found in the Sahara in the 1950s | The powers met to avoid a war among themselves
e: By 1914 only Ethiopia and Liberia were independent | It was split among seven European states | They pushed inland from those posts

# the creation of the Congo Free State
d: The parliament had no part in it, and people were forced to work for little or nothing | That fits Rhodes's company in southern Africa | That was Liberia, in the 1820s
c: Leopold wanted the colony. Trade was his excuse | The parliament did not want a colony. The king acted for himself | Ivory and rubber were the wealth he took. The mines came later
e: The profit went to Leopold and the companies | Belgium took it over in 1908 and held it until 1960 | Exports grew quickly in the 1890s

# the Battle of Adwa
d: That was Isandlwana in 1879 | Italy did that in 1935 and 1936 | Ethiopia did beat Egypt in the 1870s, but Adwa was fought against Italy
c: Italy moved south from its colony of Eritrea into Ethiopia | Britain did not try to take Ethiopia | The canal was under British control and was not the issue
e: Italy had to recognize Ethiopia's independence | Egypt was under British occupation, and Italy had lost the battle | Ethiopia kept its independence and its emperor. Its neighbors became colonies

# the Spanish-American War
d: Spain lost and gave up nearly all of its empire | That was the war of 1846 to 1848 | That was in 1867
c: Spain did not attack American ports. The Maine blew up at Havana | That fear belongs to 1917 and the Zimmermann Telegram | The Philippines were still Spanish then
e: Spain lost Cuba, Puerto Rico, Guam and the Philippines | Cuba became independent in 1902, under American influence | It was a large step into overseas empire

# the South African War
d: That was in 1879, against an African kingdom | That was during World War I | Those frontier wars went on from the 1700s
c: The Zulu kingdom had been broken up in 1879 | The canal had opened thirty years before | Britain had ended slavery in the 1830s
e: Both lost their independence in 1902 | The land and the mines went to Britain. Germany stayed out of the war | Africans were kept from power until 1994

# the spread of Social Darwinism
d: It was used to argue the opposite | That is Darwin's own theory about nature, not about nations | Missionaries often spoke this way, but on religious grounds
c: Marx explained history by class, not by race | Those teachings pointed the other way | Those who objected to evolution did not use it to defend empire
e: Conquest was called natural, as if nations were animals in a struggle to live | Racist ideas gained the look of science | The idea was used to deny colonial subjects equal rights

# the growth of export economies
d: Colonial governments seldom wanted factories that would compete with those at home | Land was turned from food to crops for sale abroad | They sold raw materials and bought manufactured goods
c: It was factories in Europe that needed raw materials | Industry was growing, and that raised the demand | Many farmers were pushed into it by taxes or by force
e: They depended on one or two crops and suffered when prices fell | Industry stayed in the ruling countries | Most of their trade was with the ruling country
"""))

# 6 Resistance & Migration
NOTES.update(history("""
# the Irish Potato Famine
d: That was in 1919 to 1921. This disaster began with a crop disease | That was an insect pest of the 1860s and later | Most of Ireland won independence in 1922, after a war and not after the blight
c: Grain was exported during the famine, and people were free to leave | The weather was damp, which helped the disease | Britain was not at war with France then, and grain was even being exported
e: It fell by about a quarter | Emigration rose sharply, and it went on for decades after the famine | The country lost people and farms

# the Taiping Rebellion
d: That was the Boxer movement of 1900 | That was the revolution of 1911 | That was in 1949
c: Poverty and defeat had shaken that confidence | Britain and France in the end helped the Qing | The rebels had a Christian leader. The Qing kept their own religions
e: The Taiping held Nanjing for eleven years and were then destroyed | Some twenty million people died, and the Qing never fully recovered | Foreign powers gained more rights in these years

# the Xhosa cattle-killing movement
d: That was the Ghost Dance of 1890 | They killed their cattle because of a prophecy, and diamonds had not yet been found | That was the Zulu in 1879
c: No such offers were made. A young woman's vision moved people to kill the herds | The Zulu were not at war with them then | Diamonds were found about ten years later, farther north
e: British control grew, since hunger had broken the power of the chiefs | Tens of thousands starved, and many went to work for settlers | The prophecy failed, and people starved

# the Battle of Isandlwana
d: That was in 1896, in another war | That was Ulundi, the last battle of the same war | That was Majuba in 1881
c: The British invaded the Zulu kingdom | The large gold fields were found in 1886 | France made no such promise. The Zulu won mainly with spears and numbers
e: Britain sent more troops, because it would not accept a defeat | Britain won the war within months | Britain broke the kingdom up and later took it for itself

# the Chinese Exclusion Act
d: That was in 1901 | That was the Gentlemen's Agreement of 1907 | This was an American law, and it kept Chinese laborers out
c: The railroads were finished, and white workers feared for their jobs | The Chinese government objected to how its people were treated | China was weak then and won no such war. The fear was about jobs and race
e: It fell sharply and stayed low for decades | Asian immigrants could not become citizens for decades | Many were driven out of towns and trades

# the Ghost Dance movement
d: Treaties had been broken again and again | That was the Xhosa in the 1850s | That was at the Little Bighorn in 1876
c: The bison had been killed off | Treaties were being broken, and the government was taking more land | Missionaries and agents tried to stop it
e: The Lakota never got them back | The movement faded after Wounded Knee | The government sent soldiers against the dancers

# the Boxer Rebellion
d: That was Hong Xiuquan and the Taiping | The Boxers attacked both, along with Chinese Christians | That was the May Fourth Movement of 1919
c: Many blamed foreigners and their railways for drought and lost jobs | Japan was taking more, not less | That rule belongs to the years before 1842. Trade was open in many ports by treaty
e: Troops of eight powers marched into Beijing and set the terms | Foreign powers gained more control and a large payment | The republic came in 1912, more than ten years later

# the White Australia policy
d: It was meant to keep Asians out | British immigrants were welcome, and the government paid for many to come | That is apartheid, from 1948
c: Employers who wanted cheap workers were against the policy. Labor unions were for it | Britain worried about offending Japan and asked for softer wording | Trade with China had little part in it
e: It fell and stayed low until the policy was given up in the 1970s | Europeans were the ones let in | Most came from Britain and later from the rest of Europe

# the migration of indentured laborers
d: That was slavery, for life. Indenture was a contract for some years | Many did, but these were workers under contract from Asia | They were recruited to go overseas
c: Slavery had ended, and planters needed workers | That trade was being closed down | No law forced them. Agents recruited people who were poor and sometimes tricked them
e: They grew and still exist in places such as Trinidad and Fiji | Many stayed when their contracts ended | The movement went the other way

# the formation of ethnic enclaves
d: They settled close together and kept both | Governments seldom did this. Migrants chose to live near one another | Some did go back and forth, but an enclave is a place where people stay
c: Few such laws existed. Migrants went where relatives and neighbors already lived | Discrimination in housing and work was one reason to live together | They wished to keep their ways
e: Shops, temples and newspapers kept them alive | Cities became more mixed, with streets that kept a language and food of their own | It went on growing until 1914
"""))

# 7 World War I & Its Aftermath
NOTES.update(history("""
# the Mexican Revolution
d: That was in 1821 | That was in 1917, in Russia | That was the defeat of Maximilian in 1867
c: A few owners held most of the land, and Díaz fixed the elections | Spain had given up long before | There were no such plans. American soldiers did enter Mexico, but after the revolution began
e: The constitution of 1917 did the opposite | He went into exile in 1911 | Mexico stayed independent and wrote its own

# the fall of the Qing dynasty
d: That was in 1868 | That was in 1949 | That was in 1368
c: The reforms came too late and angered both those who wanted more and those who wanted none | Japan took over Korea in 1910 | The Qing lost to both, and the defeats cost them their people's respect
e: Generals fought over the country for years | Yuan Shikai tried to make himself emperor in 1915 and failed | The Communist Party was founded only in 1921, and Mao won in 1949

# the outbreak of World War I
d: That was Poland in 1939 | The Lusitania was sunk in 1915, and the United States joined in 1917 | That was Alexander II in 1881. This murder was in Sarajevo
c: The powers were arming and had formed alliances | The Depression began in 1929, more than ten years after this war had ended | Fascism grew out of the war
e: Many expected that, but it lasted more than four years | It became a war of trenches, with millions of dead | Machine guns made cavalry charges hopeless in the west

# the Armenian genocide
d: That was the Holocaust | The government feared that Armenians wanted self-rule, and it turned on them | Russia was the enemy of the Ottomans, who feared that Armenians would side with it
c: Armenians had no such power. They were a minority in a state at war | It took place in wartime, under a nationalist government | Germany did not order it, though it knew and did little to stop it
e: Almost none were left in the east | They were driven out, and many fled abroad | Three men, called the Three Pashas, ran the government

# the Russian Revolution
d: The Bolsheviks pushed the Mensheviks aside | The Bolsheviks were a party, not the army, and they allowed no rivals to share power | That was in China in 1949
c: Losses, hunger and a weak tsar brought it on | German troops never reached Moscow in that war | American troops came in 1918, after the revolution
e: Russia made a separate peace in 1918 | It became a one-party state. No monarch came back | It left the war. It did not change sides

# the Treaty of Versailles
d: That was after World War II | Austria had a treaty of its own. This one laid the blame on Germany | That was the Congress of Vienna in 1815
c: Russia had left the war in 1918 and was not at the conference | France wanted large payments. Wilson had asked for a milder peace | Soviet Russia was not invited, and its leaders were against the treaty
e: Most Germans hated the treaty, and those who had signed were called traitors | Its colonies were given to the winners | They used it to win support

# the creation of the mandate system
d: They were put under foreign rule for an unstated time | Britain and France were among the winners and kept their colonies | This was the League of Nations. The United Nations came in 1945
c: Both had lost, and that is why their lands were given to others | Most Arabs had asked for independence | The League of Nations ran the system
e: Britain ruled Iraq and Palestine, and France ruled Syria and Lebanon | It got none of them back | The empire was broken up. Its Turkish core became a republic in 1923

# the founding of the Turkish Republic
d: He abolished both offices, the sultanate in 1922 and the caliphate in 1924 | That was the revolution of 1908 | That was in Iran, in the same years
c: The empire lost, and the nationalists then fought Greece | The movement was nationalist and put down communists | Britain had planned to divide it
e: Turkey gave up all three and took over European codes of law | The empire was gone. The last sultan had left the country in 1922 | Turkey had fought off the plans to divide it and stayed independent

# the use of total war
d: They called up millions and put civilians to work | Such talks came before the war and in the 1920s | That is trench warfare, a way of fighting and not of organizing a nation
c: The size of the war called for everyone's effort | Industry was strong enough to supply millions of soldiers | Such rules existed and were broken by both sides
e: They suffered hunger, bombs and loss | Governments took more control of factories, food and news | Censorship grew. Governments decided what could be printed

# the use of trench warfare
d: That is the German method of 1939 to 1941 | That is guerrilla war | That is a blockade, and Britain did use one
c: Generals kept ordering attacks. The trenches were a way to survive the guns | Both sides had huge numbers of guns | Tanks first appeared in 1916 and slowly helped to end the stalemate
e: It hardly moved for three years | The war lasted until November 1918, more than four years | Horsemen could not get past wire and guns
"""))

# 7 Depression, Dictatorship & World War II
NOTES.update(history("""
# Mussolini's rise to power
d: That was Franco | Mussolini was the enemy of the communists | That was Hitler
c: Italy was on the winning side but felt cheated of land | Many Italians were angry about the peace | The king did appoint him, in 1922, when the Fascists marched on Rome
e: Hitler and others admired him and copied his methods | Mussolini banned the Communist Party and jailed its leaders | He ended elections with a choice and banned all other parties

# the first Soviet Five-Year Plan
d: That was the New Economic Policy of the 1920s, which this plan ended | Farms were taken away from their owners, and foreign firms were not in charge | That was the Great Leap Forward in China
c: Peasants fought it, and many killed their animals first | The push came from Stalin and not from the West, though western firms helped to build some factories | The plan ended private trade, which Lenin had allowed for a time
e: It was the other way around: industry grew, and harvests fell | Harvests fell, the state took the grain, and millions starved | Farms were taken from them, and food became scarce

# the Great Depression
d: It began in the United States and spread over the world | That was in 2008 | That was in 1923
c: Too much was made, loans were risky and the war had left heavy debts | Wages had not kept up with what factories made | Most countries were on the gold standard in 1929, and it helped to spread the crisis
e: Both went the other way. In some countries a quarter of the workers had no job | Prices fell, which ruined farmers and others who had to repay debts | They raised them, and trade shrank more

# the Japanese invasion of Manchuria
d: That was Pearl Harbor in 1941 | Japan took control of Korea after 1905 | That was in 1937
c: China did not attack Japan. Japanese officers set off a bomb and blamed the Chinese | The League condemned the invasion, and Japan walked out | The Qing had fallen in 1912. Japan even put the last emperor on a puppet throne
e: It protested, and Japan left the League | Japan set up the state of Manchukuo there and held it until 1945 | Japan went on to attack the rest of China in 1937

# Hitler's appointment as chancellor
d: That was in 1923 | That was Mussolini in 1922 | Hitler was the enemy of the communists
c: Millions were out of work, and the treaty was hated | He was appointed lawfully by President Hindenburg | No Soviet army entered Germany until 1944
e: It rearmed and left the League | It took away their rights and later murdered them | The emperor, who had fled in 1918, never came back

# the Nanjing Massacre
d: That fits the siege of Leningrad | That was Pearl Harbor | That was in 1927
c: Japan was the attacker. The fighting at Shanghai was part of its invasion | The Soviets attacked there in August 1945 | The League gave no such order
e: Japan went on with the war until 1945 | It is still remembered and argued over | Peace treaties came after 1945, and the memory still causes quarrels

# the German invasion of Poland
d: That was in 1941 | That was in March 1938 | That was in 1936, and Britain and France did not go to war
c: Germany staged that attack itself and used it as an excuse | The League had failed to stop earlier attacks | Britain had promised to defend Poland
e: That began in 1914. This was the start of the Second World War | Both declared war two days later | The Cold War came after 1945, once Germany had been beaten

# the dropping of atomic bombs on Japan
d: That was in the spring of 1945, before these bombs | That was in 1941, by Japan | That was in 1949
c: Germany had surrendered in May 1945 | Japan had no nuclear weapons. Only the United States did in 1945 | The Soviets were not asked. They declared war on Japan on August 8
e: Japan announced its surrender on August 15, six days after the second bomb | It had surrendered three months earlier | More countries built them, first the Soviet Union in 1949

# the founding of the United Nations
d: That is NATO, from 1949 | That was in 1920 | That was the European Economic Community, which began in 1957
c: The League had failed, and that was the reason | The Cold War came afterward. In early 1945 the two sides were still allies | Most empires still stood in 1945
e: Wars went on, though not between the great powers | The League was closed in 1946, and the new body has no army of its own | Its members kept their governments and armies

# the Holocaust
d: That was in 1915 | That was the Gulag | That was the Blitz
c: Resistance came in answer to the killing | The killing followed Nazi beliefs, not the choices of the Allies | The racial ideology and the orders were the Nazis'
e: A convention defined it in 1948 | Nazi leaders were tried at Nuremberg | The League dates from 1920. The United Nations was founded in 1945
"""))

# 8 The Cold War
NOTES.update(history("""
# the Truman Doctrine
d: That was the Marshall Plan, a year later | That is isolationism, which this ended | This was an American promise against communism
c: That was in 1949 | That was in 1950 | That was in 1961
e: It gave up isolationism for good and promised help to others | It took on more there, with aid in 1948 and an alliance in 1949 | It never joined, and its troops stayed

# the founding of NATO
d: That was the Warsaw Pact of 1955 | That was the Marshall Plan | That was in 1957
c: Soviet troops stayed, and Berlin was blockaded | The wall came in 1961, twelve years after the alliance | Sputnik went up in 1957, eight years after the alliance was signed
e: It was split between two alliances | Soviet troops stayed in East Germany | American troops stayed, and more were sent in the 1950s

# the Chinese Communist Revolution
d: That was in 1911 and 1912 | That was in the late 1920s. Chiang lost the war that ended in 1949 | That was the Cultural Revolution of 1966
c: Peasants were for the Communists, and landlords were against them | The United States helped the Nationalists | Japan lost that war, but its invasion had weakened the Nationalists
e: It became a communist state allied with Moscow | The Nationalists fled to Taiwan, which the People's Republic has never ruled | They lost it and moved their government to Taiwan

# the Korean War
d: That was the Vietnam War | That was from 1910 to 1945 | The North attacked, and it was China that sent an army
c: Korea has never been reunified. The war began because it was divided | Japan had been defeated and disarmed | China did not invade Taiwan. It sent an army into Korea in late 1950
e: The South stayed a separate state, allied with the United States | The North stayed communist, and no peace treaty was signed | Korea stayed two states. Chinese troops went home in the 1950s

# the Great Leap Forward
d: That was the Cultural Revolution | That was after 1978 | That was in the Soviet Union
c: Mao chose this path himself, partly to be less like Moscow | Peasants were ordered into them and lost their own plots | Private farming had just been ended
e: Most of the steel from backyard furnaces was useless | Harvests fell, while officials reported great successes | The state kept control of the land

# the Cuban Revolution
d: The exiles failed there in 1961 | He came to power by armed struggle and sided with Moscow | That was in 1979
c: The government of Batista was a dictatorship allied with the United States | There was no invasion. Soviet help came later | Spain had left in 1898, sixty years before
e: Cuba became a communist state and an enemy of the United States | It stayed independent of the United States | The Soviet Union gained an ally ninety miles from Florida

# the building of the Berlin Wall
d: That was in 1948 and 1949 | It was the East that built it | That was in 1945
c: People were leaving the East for the West | NATO did not attack and had no such plan | That came in 1990, after the wall had been opened
e: Reunification took until 1990. The wall made the division harder | The Cold War went on for almost thirty years | The wall was built to stop them, and guards shot at those who tried

# the Cuban Missile Crisis
d: That was a year earlier | There were American missiles in Turkey, and they were later removed, but nobody invaded | That was in 1960
c: The missiles in Cuba were Soviet | Cuba did not invade anyone. American-backed exiles had invaded Cuba | The wall fell in 1989, twenty-seven years later
e: No nuclear weapon was used, though both sides came close | They set up a direct line between Moscow and Washington | They were taken away in return for a promise not to invade Cuba

# the Soviet invasion of Afghanistan
d: That was in 2001 | That was in 1956 | That came at the end of the Cold War
c: That government was close to falling | There was no such invasion. Iran had just had a revolution of its own | Afghanistan did not attack. Its communist rulers were losing a war against rebels
e: The war lasted nine years and ended in withdrawal | It stayed a separate country, and the Soviets left in 1989 | The United States sent money and weapons to the rebels, not troops

# the collapse of the Soviet Union
d: It broke apart. All fifteen of its republics became independent states | That was in 1990 | That was in the same years, in the Balkans
c: Growth had almost stopped, and trust in the party was gone | NATO did not invade. The change came from inside | Stalin died in 1953. The reforms were Gorbachev's
e: It had begun in the 1940s | The pact had been dissolved that same year | China's Communist Party stayed in power and went on with market reforms
"""))

# 8 Decolonization
NOTES.update(history("""
# the independence and partition of India
d: It was split into two states | That was in 1954 | That was in 1971
c: Britain left after talks, not after a defeat | The campaign took decades, and Hindus and Muslims were divided | Japan reached only the eastern border
e: Millions fled, and hundreds of thousands were killed | Both states became independent in August 1947 | It was one of the largest movements of people in history

# the creation of Israel
d: The United Nations had planned two states. Only one was declared | Syria had been a French mandate, but Palestine was a British one | That was in 1956
c: The Ottomans had limited Jewish settlement | They opposed the plan and sent armies when the state was declared | That came eight years later, in 1956
e: War broke out the next day | The first to do so was Egypt, in 1979 | Britain had just left and had handed the question to the United Nations

# the Mau Mau uprising
d: That was from 1954 to 1962 | Kenya was a British colony. The Germans ruled its neighbor to the south | That was at Sharpeville in 1960
c: Settlers kept the best land, and that was the main grievance | There was no such plan. The revolt was about land and rule | That caused some friction, but the revolt was about land and rule
e: Britain gave up Kenya in 1963 | Jomo Kenyatta, whom the British had jailed, became its leader | The two stayed separate countries, more than a thousand miles apart

# the Battle of Dien Bien Phu
d: American troops came in the 1960s. This was against the French | The French garrison was surrounded and surrendered in May 1954 | That was another war against France
c: The United States paid for much of the French war | China sent guns and advice, not an invading army | France was fighting to stay and to keep its empire in Asia
e: France agreed at Geneva to leave within months | It was divided until the war ended in 1975 | The United States took France's place as the backer of the south

# the Suez Crisis
d: The invaders were Britain, France and Israel | That was in 1882 | That was in 1973
c: It was Egypt that took it over | Britain and France wanted to keep control | The United States pressed the invaders to leave
e: Both had to withdraw under pressure from Washington and Moscow | Nasser became a hero in much of the Arab world. Egypt's king had left in 1952 | Egypt kept the canal and has run it ever since

# the independence of Ghana
d: That was Algeria, five years later | Portugal's colonies became free in the 1970s | That was Rhodesia in 1965
c: The movement used strikes, boycotts and elections | There was no such order. Britain and the Gold Coast's leaders agreed on it | Britain was among the winners, but it was short of money
e: They were encouraged. Seventeen states followed in 1960 | Britain began to leave its other African colonies, Nigeria among the first, in 1960 | Ghana became a republic in 1960

# the independence of Algeria
d: That is closer to Ghana. Algeria was French | That was Angola in 1975 | That was the Congo in 1960
c: Both wanted to keep it, and that is why the war was so long | There were about a million settlers, and they fought to stay French | Algeria was ruled as part of France, not as a mandate
e: Most settlers left for France within the year | Algeria became an independent state in July 1962 | Tunisia had been independent since 1956

# the Iranian Revolution
d: That was in 1953 | That was in Turkey, in the 1920s | That was in 1952
c: Religious leaders opposed the shah and led the protests | Soviet troops invaded Afghanistan that year, not Iran | He pushed western ways, and the clergy objected
e: Clerics took power, and the new state broke with the United States | The shah never returned and died in exile in 1980 | The new rulers crushed the communists

# the end of apartheid
d: That was from 1948 on | That was next door, from 1965 on | That was in 1910
c: The United Nations called for boycotts and an end to arms sales | Nobody invaded. The change came by talks | Gold was found in 1886. Apartheid ended about a century later
e: It ended when all adults could vote | It stayed one country. The so-called homelands were brought back into it | He was freed in 1990 and became president

# the Non-Aligned Movement
d: They joined neither side and dealt with both | That is NATO | That is OPEC
c: They wished to stay out of it | The United Nations did not ask them to choose | It was founded in 1961, at the height of the Cold War
e: Hardly any did. The Warsaw Pact was an alliance of Eastern European states | Many took aid from both sides | Both sides competed for these countries
"""))

# 9 Globalization
NOTES.update(history("""
# the Universal Declaration of Human Rights
d: That was in 1919 and 1920, about another war | Such courts are separate. This text lists rights | That was in 1957
c: The League had failed to stop the war | The Cold War was just beginning | Apartheid was just beginning in 1948 and fell in the 1990s
e: It was a declaration, not a treaty, and many governments ignored it | Abuses went on, but people now had a text to appeal to | It has no such power. The declaration persuades and cannot force

# the founding of OPEC
d: These were sellers of oil, who wanted a better price | That is the Non-Aligned Movement | That was in 1951
c: It was producers who joined together | The companies had cut the price they paid, and the producers objected | That came at the end of the 1960s. The founders were in the Middle East and South America
e: They rose steeply in the 1970s | It became a weapon in politics, as in 1973 | Producing states took over their own fields

# the economic reforms of Deng Xiaoping
d: He opened it. Closing the country had been Mao's policy | That was Mao in 1958 | That was Gorbachev in the 1980s
c: They had failed, and that was the reason | The party stayed in power and led the reforms | The two were rivals, and Moscow had no say
e: The economy grew more than tenfold, and private business spread | The party kept all political power | Farm families got land to work for themselves

# the Tiananmen Square protests
d: That was in the 1960s | The army was sent against the students | That was in Berlin, in November of the same year
c: Students wanted more freedom, not less | Students were asking for freedom at home. Taiwan was not the issue | The economy was growing, though prices were rising
e: The party kept power and jailed many of those who had taken part | Market reforms went on and grew after 1992 | That happened to the Soviet Union

# the launch of the World Wide Web
d: That was Telstar in 1962 | That was ARPANET in 1969, and the web was built on what came from it | Mobile phones are another invention. They came to use the web later
c: That was in the 1800s | There were none. Computers were spreading | It came out of a physics laboratory in Switzerland, not out of politics
e: Finding and sending information became faster and cheaper | Trade went online around the world | Newspapers lost many readers, and email took the place of letters

# the creation of the European Union
d: That is NATO | That was the Soviet bloc | That was in the 1880s
c: Members wanted to do away with both | They already had a common market and wanted to go further | The euro came later, in 1999
e: Many border posts were taken away | Tariffs among members were already gone, and border checks were cut | The parliaments still sit, and each state keeps its flag

# the Rwandan genocide
d: Most victims were Tutsi, and it lasted about a hundred days | That was in Bosnia in 1995 | That was in the 1970s
c: Hutu and Tutsi share religions. Colonial rulers had hardened the line between them | Belgium had left in 1962. The killers were Rwandans | Rwanda has no oil fields to speak of
e: It was blamed for doing too little | The Security Council cut its force from 2,500 to 270. A rebel army ended the killing | Rwanda stayed one country, under a new government

# the founding of the World Trade Organization
d: That is the International Monetary Fund | That is the United Nations | That is NAFTA, from 1994
c: Its members wanted lower tariffs, not higher ones | Trade was growing fast in those years | No such ban existed. Countries were already bargaining over trade
e: Trade grew quickly as markets were opened | Tariffs went on falling in most member states | Laws had to fit the rules, but each country kept its own

# the Kyoto Protocol
d: That was the test ban treaty of 1963 | That was the Montreal Protocol of 1987 | That fits the World Trade Organization
c: The concern was warming, not the ozone layer | Many oil companies worked against limits | Temperatures were rising, and that was the reason for the talks
e: Warming has gone on, since the cuts were small and many countries had no targets | It asked some countries to cut by a few percent | Research went on and grew, and later reports were more certain

# the Green Revolution
d: It relied on chemicals, water and new seeds, and its gains were in poorer countries | Collective farms often produced less, not more | The gains were in wheat and rice
c: Most people in these countries still farmed. The fear was of too little food | Farmers who could afford them took them up | Food was short, and famine was feared
e: Harvests rose, and so did the use of both | Famine became rarer, because yields rose | The new seeds needed more water
"""))


def note(name, kind, option):
    """The note on one wrong answer, with its closing period."""
    said = NOTES[name][kind][WRONG[name][kind].index(option)]
    return said if said.endswith((".", "?")) else said + "."
