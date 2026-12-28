"""Why each written wrong answer in wrong_euro.py is wrong.

The blocks have the shape of wrong_euro's: for every development three notes on its wrong descriptions (d),
three on its wrong causes (c) and three on its wrong effects (e), in the same order as the wrong answers there.
A note says what is true instead, so that a student learns something from the option chosen.
"""
from __future__ import annotations

from .wrong_answers import history
from .wrong_euro import WRONG

_BLOCKS = """
# the invention of the printing press
d: Gutenberg printed with movable type. Paper mills were older, and paper was already cheaper than parchment | Faster scribes still copied one book at a time. The press made hundreds of copies from one setting of type | Libraries lend books that already exist. They do not make new ones
c: Rome gave no such order. Printed Bibles followed the press and were not its cause | Gutenberg worked in Mainz before 1453, and Byzantium had no printing trade to bring | Italian banks used coins and letters of credit. Paper money came centuries later
e: The church tried censorship, with an Index of banned books, because it was losing control | The press did the opposite. It encouraged books in German, French, English and other spoken languages | Prices fell sharply, since one press could turn out hundreds of copies

# the fall of Constantinople
d: No crusade took the city back. It became the Ottoman capital | The Ottomans besieged Vienna in 1529 and 1683 and never took it | The conquerors were Ottoman Turks under Mehmed II, and they stayed
c: Venetians helped to defend the city. The Ottomans took it by cannon and assault | The last emperor, Constantine XI, was a Christian and died in the fighting | Latin rulers had left in 1261. In 1453 the ruler and most of the people were Greek
e: The Ottoman Empire grew for more than a century after 1453 | Trade went on, but the Ottomans taxed it, and western merchants went on looking for other routes | A union with Rome had been tried and rejected. After 1453 the sultans supported a separate Orthodox church

# the voyage of Columbus
d: Portugal had turned Columbus down. Its captain Cabral reached Brazil in 1500 | This is close to John Cabot's voyage of 1497. Columbus sailed for Spain | That was the expedition of Magellan and Elcano, from 1519 to 1522
c: Prester John drew the Portuguese down the coast of Africa, not Columbus across the ocean | Nobody in Europe knew of these peoples before 1492 | Granada brought Spain land enough. The crown was looking for gold and spices
e: Portugal, not Spain, won that trade after da Gama reached India in 1498 | Portugal went on and reached India around Africa six years later | The Ottomans kept their power there through the next century

# the Treaty of Tordesillas
d: The two crowns divided the new lands. They did not share them | France and Spain went on fighting over Italy until 1559 | England was not a party to the treaty and had no colonies yet
c: Europeans had not yet met either empire in 1494 | Cabot's voyage for England came in 1497 and the French voyages later still | Potosí was found in 1545, fifty years after the treaty
e: This turns the two round. Brazil lay east of the line, and Mexico and Peru lay west of it | Neither country accepted it, and both later founded colonies there | Spain kept its American claims. The Asian route fell to Portugal

# the voyage of Vasco da Gama
d: This was Magellan's expedition, sailing for Spain in 1521 | This was Cabral's fleet in 1500. Da Gama had already been to India | The Dutch arrived about a century later
c: Portugal found a way around the Ottomans. It did not defeat them first | Columbus believed to the end that he had reached Asia | No Indian ruler had asked for them. Calicut was surprised to see the ships
e: Portugal held ports and forts. The Mughals and later the British ruled large parts of India | Venice lost ground, because pepper now also came by sea around Africa | Spain put its strength into the Americas in these years

# the publication of The Prince
d: The book is famous for the opposite advice: a ruler must learn how not to be good | This is The Book of the Courtier, printed in 1528 | This is More's Utopia, printed in 1516
c: That peace ended with the French invasion of 1494, and the wars that followed shaped the book | Machiavelli wrote it for the Medici rulers of Florence, not for the pope | The republic of Florence had fallen in 1512, and Machiavelli had lost his post
e: Italy stayed divided, and Spain ruled much of it | The church put the book on its list of banned works in 1559 | Machiavelli died in 1527, before the book was printed

# the rise of Italian humanism
d: This is the reverse. Humanists turned away from the scholastic learning of the universities | That describes the Scientific Revolution, which came later | That was the message of preachers such as Savonarola, not of humanists
c: Humanism began in the Italian cities, among teachers and secretaries, not in royal foundations | The universities of Italy stayed open during the Schism | Humanists chose these languages themselves. No order from the church lay behind it
e: Humanists widened education, and artists studied the human body more closely than ever | Educated people read more Latin and Greek, not less | Comparing manuscripts was the humanists' great skill. Valla used it to expose a forged papal document

# the Columbian Exchange
d: Neither crown gave up its American colonies in this way | Precious metal moved in the other direction, from America to Europe | That trade was carried on in Asia. The Columbian Exchange crossed the Atlantic
c: Land routes to China had been used for centuries and did not touch the Americas | There was no such treaty. Contact came with voyages and conquest | No such law was needed. Plants and animals crossed with every ship
e: This turns the two round. It was Native Americans who died in huge numbers | Smallpox, measles and other diseases cut their numbers by most estimates by more than half | Wheat grew well in Mexico and on the plains farther north and south

# the rise of the new monarchies
d: These kings called assemblies less often and tried to rule without them | The kings came out of these struggles stronger than the nobles | Italy remained divided into rival states
c: Cannon helped kings, who could afford them, against the castles of nobles | It was the popes who gave way. Kings of France and Spain gained a say over church posts | Towns and trade recovered after 1450 and paid the taxes on which kings relied
e: Towns grew, but they lost independence to kings | Kings limited private armies and built up their own | Royal courts and officials took over more and more of what lords had done

# the Northern Renaissance
d: Erasmus made fun of the scholastic theologians and called for reform | Northern scholars studied Greek and Latin eagerly, above all in order to read the Bible better | Northern painters kept religious subjects and added scenes of daily life
c: Humanism crossed the Alps before the Reformation, by way of students, traders and books | No emperor gave such an order | Many northerners studied in Italy and carried what they had learned home
e: The Bible was at the center of their work. Erasmus published the Greek New Testament | Interest grew, and it prepared the ground for Luther | Influence ran mostly from Italy to the north, and Italians kept to classical forms

# the Atlantic slave trade
d: The great majority were taken to the Caribbean and Brazil | African rulers and merchants sold captives on the coast. The ships were European and American | Some came to English colonies, but enslaved Africans did most of the work on sugar plantations
c: There was a shortage of labor, not a surplus | No pope made such a rule | Demand for sugar was rising, and that is why planters wanted more workers
e: Sugar needed a great deal of labor, and planters went on buying people to grow it | The trade took away millions of people and spread war in the interior | It lasted more than three centuries because it was profitable

# the posting of the Ninety-five Theses
d: In 1517 Luther still accepted the pope. He attacked the sale of indulgences | That was a step of the Swiss Reformation, in the 1520s | He did so in December 1520, three years later
c: The Mass was already in Latin. Luther later put it into German | He was excommunicated in January 1521, and the Diet met after that | The money that angered Germans was going to Rome, not to the emperor
e: They went on being sold for years. The Council of Trent ended their sale in the 1560s | When the council finally met, it rejected Luther's main teachings | Several princes protected Luther, and the empire split

# the Diet of Worms
d: He refused to take back what he had written | The Diet declared him an outlaw | Luther faced the emperor, Charles V. He and the pope never met
c: The peasants rose in 1524, three years after the Diet | The pope had already condemned his views in 1520 | It was the emperor who called him there, and some princes were on his side
e: He was taken to the Wartburg castle for safety and lived until 1546 | Charles V banned his writings and remained a Catholic | The elector of Saxony hid him from the church and the emperor

# the German Peasants' War
d: They used the reformers' own language, and most lords who fought them were Catholic or Lutheran princes defending their rights | That was the Knights' Revolt of 1522 and 1523 | Some towns did expel their bishops, but this was a war in the countryside
c: No such order was given. The peasants had asked for preachers of the gospel | Lords had been raising dues and closing off woods and streams | Luther told them to keep the peace and in the end urged the princes to crush them
e: Serfdom lasted in parts of Germany into the 1800s | He took the side of the princes and kept their protection | This was one of their demands, and it was refused

# the English Act of Supremacy
d: The act took the pope's authority away altogether | The Book of Common Prayer came in 1549, under Edward VI | That was a second act, in 1559, for a church that was Protestant in doctrine
c: Henry had written against Luther and kept most Catholic beliefs | The monasteries were closed after the act, from 1536 | The first push came from the king, who wanted his marriage ended
e: The church changed its head in 1534. Protestant worship came under Henry's son | The crown broke with Rome and took the monasteries' land | Rome never accepted it, and Henry was excommunicated

# the founding of the Jesuits
d: Jesuits worked in the world as teachers, confessors and missionaries | That was a reform of an older order of nuns, led by a woman | That was the Roman Inquisition, set up in 1542
c: Ignatius had been a soldier, but his order fought with schools and sermons | Universities were growing, and the first Jesuits met at the University of Paris | Granada's Muslims had been forced to convert decades earlier
e: The order opened hundreds of schools and sent missionaries as far as Japan | The Jesuits worked to win Protestants back to Rome | They worked across Europe and in Asia and the Americas

# the Council of Trent
d: Trent rejected both ideas. It taught that works matter and kept priests unmarried | Protestants took almost no part, and no agreement was reached | The council left the authority of the pope stronger
c: Charles V beat the Lutheran princes in 1547, when the council had already been sitting for more than a year | The council met to deal with doctrine and reform, not to pay for a war | The Turks were a danger to Hungary and Austria, not to Rome
e: The Latin Mass and the celibacy of priests both stayed | Trent forbade this and told bishops to live among their people | The split between the churches became permanent

# the Peace of Augsburg
d: The choice belonged to the prince. Subjects had to follow or move away | The emperor had tried this by war and failed | Calvinism was left out until 1648
c: He won a battle in 1547 but could not keep his victory | No pope recognized it, and the pope of the time objected to the peace | The council condemned Lutheran teaching, and it went on sitting until 1563
e: Germany was now divided by law | That came with the Peace of Westphalia, ninety-three years later | Each prince gained that power, and the emperor lost it

# the Edict of Nantes
d: France stayed Catholic, and so did its king | Louis XIV did this in 1685, when he revoked the edict | That was the massacre of Saint Bartholomew's Day in 1572
c: The pope was unhappy with the edict | The League had been worn down by 1598. Henry IV had defeated it or bought its leaders off | Paris held out against them. Henry entered it only after he had become a Catholic
e: Protestants remained a minority of perhaps one person in ten or fewer | They were allowed to stay, to worship in certain places and to keep fortified towns | It brought peace. Fighting returned only in the 1620s

# the Peace of Westphalia
d: The emperor's hope of ruling Germany was at an end | Those wars had been settled in 1559 | Spain accepted that the Dutch were independent
c: Neither side had won. That is why they made peace | The pope's envoy tried to mediate, but the pope condemned the result | The Ottomans did not take part in the war
e: The powers ignored the pope's protest | It stayed a loose union of some three hundred states | Calvinism was accepted as a lawful faith

# Calvin's reform of Geneva
d: Geneva had thrown off both the bishop and the duke before Calvin came back | In 1553 the city burned Michael Servetus for denying the Trinity | That happened in Germany, in 1534 and 1535
c: Geneva was not an imperial city, and no emperor asked for a Protestant creed | Luther and the Swiss had fallen out over the meaning of communion | The citizens had voted for the Reformation in 1536
e: It has stayed a center of Protestant learning | It spread to France, Scotland, the Netherlands, Hungary and later New England | They stayed apart and often quarreled

# the Thirty Years' War
d: The Bohemians were beaten in 1620, but Denmark, Sweden and France came in | The Dutch war with Spain was fought in the Low Countries. This one began in Prague | The French Wars of Religion had ended in 1598
c: The Habsburg emperors were firm Catholics, and that was what the Bohemians feared | The Ottomans kept their peace with the emperor during the war | The popes never recognized Lutheranism
e: He tried in 1629 and could not keep it up | France joined the Protestant side in order to weaken the Habsburgs | Some regions lost a third of their people or more

# the European witch hunts
d: Most trials took place in the German lands, Switzerland, France and Scotland. Spain and Portugal held few | Most of the accused were women, and many were old and poor | The trials were held by regular courts, which used torture to get confessions
c: Interest in experiment did more to end the trials than to start them | Protestants and Catholics both tried witches | Torture and rumor were widely allowed. When judges restricted them, convictions fell
e: Enlightenment writers mocked the belief in witches, and trials became rare | The worst years came after 1555, between about 1580 and 1650 | Trials took place, and ended, on both sides

# the English Civil War
d: The crowns had been joined in one king since 1603. The question was how he might rule | Nobles and towns were found on both sides | James II was driven out in 1688, almost without a battle in England
c: It was the king's party that was suspected of leaning toward Catholicism | Charles did fight Spain in the 1620s, and paying for it was one source of trouble | James I followed Elizabeth peacefully in 1603
e: The monarchy came back in 1660 | He refused to give way and lost his head | It was the king who was removed in 1649. A part of Parliament went on sitting

# the personal rule of Louis XIV
d: He did without a chief minister after Mazarin died in 1661 | The Estates General did not meet between 1614 and 1789 | The move was the other way, from Paris to Versailles
c: Louis XIV was that heir. He became king at the age of four | The nobles had fought the crown in the Fronde, and France's parlements were law courts | It had not met since 1614
e: The king's army replaced the armies of the nobles | No such body met during the whole reign | He worked at governing almost every day, and royal power grew

# the revocation of the Edict of Nantes
d: He took away the rights that they had been given in 1598 | The Jesuits kept their place at court. The king's confessors were Jesuits | That was in the 1590s, long before
c: The Huguenots had lost their fortresses in the 1620s and were loyal subjects | The pope had quarreled with Louis over other things. This was the king's own idea | The Estates General had not met since 1614
e: The craftsmen left France and made its rivals richer | They had lost those towns under Richelieu and could not fight | France became less tolerant, and few Catholic rulers changed their laws until the next century

# the Glorious Revolution
d: James II was the Catholic. The throne went to his Protestant daughter Mary and her husband | That was the Restoration of 1660 | George became king in 1714, under a law made after 1688
c: He favored his fellow Catholics, and that was what alarmed people | Few wanted another republic. They looked for a king who would respect the law | He was alive, and the birth of his Catholic son in 1688 brought on the crisis
e: The Bill of Rights took that power away and called for frequent parliaments | Catholics had to wait until 1829 to sit in Parliament | The monarchy remained, limited by law

# the founding of St. Petersburg
d: Catherine founded ports on the Black Sea, but the capital stayed in the north | That was done by the Bolsheviks in 1918 | Ivan ruled in the 1500s and pushed east. This city faces west
c: The Swedes never reached Moscow. Napoleon's army was there when it burned in 1812 | Most nobles disliked the damp new city and had to be ordered to build there | The church had lost influence under Peter. The city was his own plan
e: Peter opened Russia to western trade, dress and learning | Peter took the coast from Sweden and kept it | Peter made nobles serve the state

# the Peace of Utrecht
d: Philip V, a Bourbon, kept the Spanish throne | The treaties said that the two crowns could never be joined | That was the Peace of Aix-la-Chapelle in 1748
c: Louis was close to exhaustion after a string of defeats | He died in 1715, after the main treaties had been signed | Britain backed a Habsburg claimant. Britain and Austria fought on the same side
e: The peace was meant to stop just that, and it largely did | Spain lost Gibraltar to Britain and its Italian lands to Austria | Britain pulled ahead of the Dutch, and it was Britain that gained Gibraltar

# the Dutch Golden Age
d: The Dutch grew rich by sea and by trade, and merchants held most of the power | The lead passed from Antwerp in the south to Amsterdam in the north | The Dutch lived by foreign trade
c: Spain was the enemy, and its silver went to Seville | Nobles were few. Merchants and city councils led the state | The country had no such mines. Its wealth came through its ports
e: Merchants and city councils kept the lead, and nobles counted for little | Many faiths lived side by side, though the Calvinist church was favored | Antwerp had declined. Amsterdam was the center

# the rise of Prussia
d: That describes the Austrian Habsburgs | Its army was very large for its size, and its estates lost power | That was the work of Peter the Great, a Romanov
c: Brandenburg was poor and had little to mine | The two families stayed apart and became rivals | Small lands in the west came by inheritance, and the Rhineland came only in 1815
e: Prussia had a small coast and almost no colonies | The rulers left the Junkers in command of their peasants in return for service | Austria stayed a great power and Prussia's chief rival

# the development of mercantilism
d: Mercantilists wanted more control, not less | The aim was to sell more than one bought | Colonies were prized as sources of goods and as protected markets
c: That was the argument of its critics | Trade overseas was growing fast, and states fought over it | Smith attacked such regulation in 1776. It was not his idea
e: States competed for more colonies | Tariffs and rules such as the Navigation Acts grew stricter | Governments cared about them more than ever, since armies were paid in coin

# the Agricultural Revolution
d: The new rotations did away with fallow by planting clover and turnips | Serfdom grew harsher in the east in this period | Livestock became more important, for meat, wool and manure
c: Towns were growing and needed more food | Parliament passed hundreds of acts to allow enclosure | These came in the 1800s, long after it had begun
e: Food supplies rose, and Britain's population grew quickly after 1750 | Common rights were lost, and many villagers moved to towns | Fewer workers could feed more people

# the partitions of Poland
d: The three powers took the land. They did not guarantee it | Neither had the strength. Poland's three strong neighbors divided it | The nobles tried to save their state with a new constitution in 1791
c: Poland was weak, and its king was elected by the nobles | Peasants did not take power. The trouble was among nobles and foreign powers | The last king was a Catholic
e: Poland disappeared as a state, and three foreign rulers governed its people | Napoleon set up a small Duchy of Warsaw, but Poland did not return until 1918 | Russia gained the largest share and played a leading part in Europe

# the publication of Copernicus's sun-centered theory
d: Copernicus kept circles. Kepler found the ellipses about sixty years later | That was the compromise of Tycho Brahe. Copernicus set the Earth itself in motion | That was in 1610, sixty-seven years later
c: The telescope came into use only around 1609 | The church asked for no such proof, and there was no telescope yet | Newton published his law in 1687
e: The church put the book on its list of banned works in 1616 | Mathematics became more important in astronomy, not less | Aristotle had put the Earth at the center, so his account was the one in doubt

# the trial of Galileo
d: Copernicus died in the year his book came out, long before the trial | The court made Galileo take back what he had said | The court was Catholic and sat in Rome
c: Kepler said so. Galileo went on believing in circles | The book was printed in Florence, with a license from the church's own censors | Newton was born after Galileo's trial, in the winter of 1642
e: The book in which he defended Copernicus stayed banned until the 1800s | Research went on in Catholic lands, though people wrote with more caution | The ban on teaching the theory as fact outlived him by more than a century

# the publication of Newton's Principia
d: That was the theory of Descartes, which Newton set out to refute | That was William Harvey, in 1628 | That is the method of Descartes. Newton started from measured motions
c: The calendar had been reformed in 1582 | Descartes did not put the Earth at the center, and Newton's work ended the old system | The Society printed a book that destroyed the vortex theory
e: The lesson people drew was that reason could explain it | The church did not ban the book, and gravitation spread through Europe | It showed what mathematics could do and raised its standing

# the publication of Locke's Two Treatises of Government
d: That was Hobbes, in Leviathan. Locke said that people may remove a bad ruler | Locke's first treatise attacks this very idea | Locke counted property among a person's natural rights
c: That happened in 1793, a century later | Locke was an opponent of the Stuarts and wrote against absolute power | That came in 1776 and borrowed from Locke
e: His book was used against such rulers | Parliament had just won that power and kept it | The idea of natural rights spread and shaped the revolutions of the next century

# the publication of The Spirit of the Laws
d: He feared any body that held all the power, even an elected one | That was closer to Voltaire's hope. Montesquieu trusted in divided power | That was a different book, On Crimes and Punishments, in 1764
c: He thought that France had come too close to despotism under Louis XIV | The Revolution began in 1789, forty-one years later | That was written in 1787, and it borrowed from him
e: The Constitution of the United States divides power, as he advised | The kings went on quarreling with the high courts and gave way on nothing lasting | Many of them took limited government as their goal

# the publication of the Encyclopédie
d: The work poked fun at church teaching, and the pope condemned it | That was Voltaire's Candide, in 1759 | That dictionary came out in 1694
c: The crown took away its permission in 1759 | The church was hostile to it | Censors were still at work, and the editors had to be careful
e: Thousands of sets were sold in France and abroad | Schools were mostly run by the church and did not use it | The church went on opposing them

# the publication of The Social Contract
d: Rousseau spoke of the whole people, not of owners alone | He argued the reverse in an earlier essay, and it made him famous | That was Hobbes's Leviathan, in 1651
c: He thought such a government had no right to rule | He said that the English were free only on election day | The book came out twenty-seven years before the Revolution
e: The book denies that anyone rules by right of birth or by God's choice | The idea of the people's rule grew stronger, as 1789 showed | He quarreled with most of them, Voltaire and Diderot among them

# the publication of The Wealth of Nations
d: That was the mercantile system, which Smith attacked | That was a socialist idea of the next century | That was a clergyman, Thomas Malthus, writing in 1798
c: Smith thought that Britain had grown rich in spite of that policy | Factory towns were only beginning in 1776 | The war had started, but the colonies were lost only in 1783
e: Britain did loosen its trade laws, though slowly | High grain tariffs came in 1815, against Smith's advice | He showed that wealth is what a nation makes and uses, not its gold

# the rule of the enlightened absolutists
d: They kept all the power and used it to carry out reforms | Those two ruled earlier and did not claim to serve their people in the Enlightenment's way | Voltaire stayed with Frederick and Diderot visited Catherine, but neither governed
c: These rulers had no strong parliaments to face | Most of the reforms came before 1789, and the Revolution made rulers cautious | Most church leaders were against toleration
e: Joseph II tried to ease serfdom, and much of what he did was undone | That change came through revolutions, after 1789 | Frederick and Catherine relied on their nobles and favored them

# the publication of Bacon's Novum Organum
d: That is the method of Descartes | Bacon complained that people trusted the ancients too much | That was Galileo's work. Bacon wrote about method
c: The Society was founded in 1660, long after Bacon's death. It looked back to him | Newton was born in 1642, twenty-two years later | Bacon was an English Protestant and wrote against relying on Aristotle
e: They did more experiments, and scientific societies were founded to share them | Aristotle was taught for generations more | Bacon made few experiments of his own, and he did not accept Copernicus

# Voltaire's campaign for toleration
d: He spent years attacking that very thing | He believed in a God who made the world, and thought that religion kept order | Voltaire distrusted the crowd and hoped for a wise and enlightened king
c: Protestants gained civil status only in 1787, after Voltaire's death | He stayed a critic of all churches, Calvin's included | No pope gave such an order
e: The courts cleared Calas's name in 1765, and public opinion turned against such cases | He died in his bed in Paris in 1778, a famous man | They went on criticizing it, and Voltaire led the way

# the Seven Years' War
d: The sides are mixed up. Britain and Prussia were partners | That was the American Revolution, which began twelve years after this war | That was a war of 1701 to 1714, and France fought on the side of the Spanish king
c: The Revolution began in 1789, a generation later | That dispute caused a war half a century earlier | Those taxes came after the war and because of it
e: This turns the result round. Britain won in both places | Prussia kept Silesia and proved its strength | Britain gained Canada and Florida and kept its thirteen colonies

# the storming of the Bastille
d: That was the march of the women in October 1789 | That happened on August 10, 1792 | That was the Tennis Court Oath, taken a few weeks earlier
c: The royal family's flight was in June 1791 | The king was put to death in 1793 | France declared war in 1792, three years later
e: The king had to accept the Assembly and wear the colors of Paris | The republic came three years later | Peasants attacked manors, and in August the Assembly gave up the feudal rights

# the Declaration of the Rights of Man and of the Citizen
d: Women were left out, as Olympe de Gouges pointed out in 1791 | That was done by the Convention in 1792 | That happened in the autumn of 1793
c: The king delayed his approval, and the clergy did not write it | The pope condemned the principles of the Revolution | The Terror began four years later
e: It declared that all men are equal before the law and ended such privileges | French women could not vote until 1945 | Most kings feared it and tried to keep such ideas out

# the Haitian Revolution
d: The colony was French, and freedom was won by war | It was the enslaved who won, against slavery | The Spanish side of the island was not where the rising began
c: The sale came in 1803 and followed the French defeat in the colony | Britain ended the trade in 1807 | Sugar was selling well, and the colony was the richest in the Caribbean
e: Napoleon's army tried to do this and failed | It became independent. Louisiana was the land sold to the United States | Slavery lasted in the United States until 1865 and in Brazil until 1888

# the Reign of Terror
d: That was the government after the Terror, from 1795 to 1799 | That was the night of August 4, 1789 | That came ten years later, under another ruler
c: The king had already been executed, in January 1793 | The war was going on and at first went badly | Napoleon took power in 1799, five years after the Terror had ended
e: That happened in 1814, after Napoleon | He led for about a year and died on the guillotine | It lost its powers after his fall

# the coup of Brumaire
d: The republic was founded in 1792, when Napoleon was a young officer | He became emperor in December 1804, five years after the coup | That was in 1795, and it made his name
c: The Directory was weak and disliked. That gave him his chance | The Concordat with the pope came two years after the coup | There were five Directors. Two of them helped to plan the coup
e: The Bourbons came back in 1814, when he had been defeated | There were assemblies, but they had little power | A short peace came in 1802 and lasted about a year

# the Napoleonic Code
d: The Code kept the end of privilege that the Revolution had brought | It put wives under the authority of their husbands | That was a separate agreement with the pope, in 1801
c: The Code was the work of lawyers and rested on civil law | It confirmed that feudal courts were gone | The aim was one law for the whole country
e: French rule ended serfdom and feudal dues in many of these lands | The Code gave husbands control of it | One code replaced the many local laws

# the invasion of Russia
d: He reached Moscow, and the tsar refused to make peace | That was the war in Spain, from 1808 | That was the battle of Trafalgar, in 1805
c: Russia had not attacked. Napoleon crossed the border first | The tsar did not ask for this before the war | Britain made peace with Russia only after the invasion had begun
e: Russia opened its ports to Britain again | It broke his power within two years | Britain paid his enemies until he was beaten

# the Congress of Vienna
d: France kept nearly its old borders and was soon treated as a great power | Most of the powers distrusted constitutions and wanted lawful kings back | The empire had ended in 1806 and was replaced by a loose German Confederation
c: They wanted to contain those ideas | The powers feared nationalists and ignored them | Napoleon had been beaten and did not take part
e: They were disappointed, and revolts followed in the 1820s and 1830s | France was back among the great powers by 1818 | No war among all the great powers came until 1914

# the rise of Romanticism
d: That describes Neoclassicism, which Romantics rejected | That is closer to Realism, after 1848 | That was Cubism, which began about 1907
c: Romantics rebelled against the rule of reason | Romantics disliked the needs of industry | Photography was announced in 1839, when Romanticism was already old
e: They collected folk tales and national legends in their own languages | Romantic writers put feeling and imagination first | The Grimm brothers and others treasured them

# the Continental System
d: The ban was aimed at Britain. Napoleon wanted French goods to sell across Europe | Napoleon issued the ban, and it was against Britain | He was trying to shut them out
c: Britain's navy was stronger than ever | British manufacturers were the ones that he hoped to ruin | The target was Britain, and France made the rule
e: Britain found other markets, and the blockade hurt Europe too | Smuggling grew, and French ports lost their trade | Both broke with it, and he sent armies against them

# the improvement of the steam engine by James Watt
d: That was Newcomen's engine, in 1712. Watt made it far more efficient | That was the work of Richard Arkwright, in the same year | That was done by Abraham Darby, in 1709
c: Steam railways came sixty years later | Coal was plentiful. The old engines wasted it | There was no such prize. Watt's partner, Boulton, put up the money
e: Steam engines burned coal, and more of it was mined | That was true of water power. Steam set factories free | Spinning and then weaving moved further into factories

# the opening of the Liverpool and Manchester Railway
d: Canals had been carrying coal for seventy years | Railways crossed the Alps from the 1850s on | That was in London, in 1863
c: It was built by businessmen, for trade | The mines near Manchester were busy, and the railway used their coal | British railways were built by private companies
e: Railways took trade away from the canals | Rails, bridges and engines needed more iron and coal than before | The line helped Manchester's cotton to reach the sea

# the Factory Act
d: The act was about children. Wages were left to the market | That was the Reform Act of 1832 | Unions had been legal, with limits, since 1824
c: Owners could find child workers easily, and most of them opposed the act | The Charter was written in 1838, five years after the act | The cholera of 1832 led people to think about drains, not about working hours
e: It applied to textile mills, and older children could still work | It sent inspectors into the mills for the first time | It had nothing to do with unions

# the repeal of the Corn Laws
d: Britain took such tariffs away in 1846 | Grain was allowed in, not kept from going out | That had been done in steps, in 1813 and 1833
c: Landowners wanted to keep the tariffs | Farm laborers had little voice. The campaign came from the towns | Harvests were poor, and potatoes were rotting in Ireland
e: The aim was cheaper bread, and landowners lost their protection | Britain kept to free trade until the 1930s | It was a defeat for them

# the publication of The Communist Manifesto
d: They argued that the two classes are enemies | That was an earlier kind of socialism, which Marx called utopian | Mill was a liberal, and On Liberty came out in 1859
c: It was printed in February 1848, as the risings were beginning | Wages had been low, and the 1840s were hungry years | A few socialists joined the French government only after the book appeared
e: The risings of 1848 failed within two years | Liberals defended private property, which the Manifesto wanted to abolish | Unions grew, and many had ties to socialist parties

# the Great Exhibition
d: France held its own exhibitions later. This one was in London, under glass and iron | The natural history museum in London opened thirty years later, in 1881 | It was a British event, though other countries sent goods
c: Germany was still far behind in 1851 | Slavery in the empire had been ended in the 1830s | The Crimean War began in 1853, two years later
e: British goods sold around the world for decades more | Most visitors came away impressed by British machines | Britain was moving toward free trade

# the growth of industrial cities
d: Steam let factories move into towns, and people followed the work | This was Haussmann's work in Paris in the 1850s and 1860s. It did not happen in Manchester | The fastest growth was in new factory and port towns
c: No such law existed. Owners built where they liked | People moved by themselves to find work | Farm families were large, and there was too little work for them
e: City death rates stayed higher for most of the century | In time governments passed health acts and built sewers | Most stayed, and more kept coming

# the rise of the middle class
d: That describes the organized working class | Their share of wealth and power was slipping | Most growth was in towns, not on small farms
c: Such privileges held the middle class back, and many were being removed | Trade and industry were what created it | It grew beside the aristocracy and in part against it
e: Its hold grew weaker as businessmen gained wealth and votes | The ideal was that such wives stayed at home | Classes grew further apart in how they lived

# the Second Industrial Revolution
d: That was the first Industrial Revolution, a century earlier | That came about a hundred years after this one | Canals and turnpikes belonged to the first stage of industry
c: Those machines started the cotton industry in the 1760s and 1770s | Both were being dug in larger amounts than ever | Laboratories were growing, and firms hired chemists and engineers
e: Its older industries lost their lead, and it was slow to take up the new ones | Steel, chemicals and electricity now grew faster | Demand for steel and power kept growing

# the Concert of Europe
d: They wanted to hold such movements down | They worked together on politics. Tariffs stayed | They sent their own armies when they thought it necessary
c: Liberals and nationalists were the people it was meant to control | Britain had spent years fighting Napoleon and wanted him kept away | Its founders were thinking of thrones and borders, not of markets
e: They helped to crush those governments | Britain disliked these interventions and drew back from the congresses | The borders of 1815 mostly held, though Greece and Belgium won their independence

# the Chartist movement
d: The Charter asked for the vote for men only and left the Lords alone | Those were the Luddites, about 1811 to 1816 | The Rochdale shop opened in 1844, but the Chartists looked to Parliament
c: That act left out nearly all working men, and their anger at it helped to start the movement | The late 1830s were years of slump and hunger | Paying members was a demand of the Charter. No government had offered it
e: It was turned down for the third time in that year | Five of the six were law by 1918, the secret ballot among them | The great meeting of 1848 ended peacefully

# the revolutions of 1848
d: The crowds wanted the reverse: constitutions and national rights | Those struggles were fought in the 1810s and 1820s | There was a Polish rising of that kind in 1830 and another in 1863
c: Harvests had failed from 1845 on, and food was dear | Conservatives were the ones in power | The Bolsheviks took power in 1917, sixty-nine years later
e: The assembly at Frankfurt failed to unite Germany, and Italy was united later and by war | Kings and emperors were back in control within two years | Most were defeated, and the Austrian Empire held together

# the Crimean War
d: That was in 1827, at Navarino. In the Crimea Russia was the enemy | India was not fought over in this war | Prussia stayed out, and Austria only threatened to join in
c: Britain wanted to keep Russia away from Constantinople and the Mediterranean | Russia had moved first, into the lands on the Danube | Austria took over the running of Bosnia in 1878
e: Russia lost, and had to give up its Black Sea fleet for a time | Austria and Russia were now enemies, and the old partnership was finished | The victors had fought in order to keep that empire alive

# the publication of On the Origin of Species
d: Darwin thought that change was slow and gradual | That was the belief that he questioned | Mendel worked with garden peas. His paper of 1866 was hardly noticed at the time
c: He drew on animals, plants and fossils, many of them seen on his voyage to South America | The structure of DNA was found in 1953, almost a century later | Peas were Mendel's subject, and the churches had asked for nothing
e: Slow change needs a very old Earth, so his theory fitted with it | Many church leaders objected, and geologists kept their long ages | The book did more than any other to end it

# the emancipation of the Russian serfs
d: Russia had no parliament until 1906 | That reform came in 1906, under Stolypin | They had to pay for their land over forty-nine years
c: Unrest was growing, but no such rising had come. The tsar wanted to act before one did | Most nobles were against it, since they lost their labor | Russia lost the Crimean War, and defeat was the reason for reform
e: They owed payments for land that was often too small to live on | Nobles kept a large share, and often the best of it | Industry grew mainly from the 1890s

# the unification of Italy
d: The pope was against it and kept Rome until 1870 | Mazzini wanted a republic, but Italy got a king | Garibaldi drove the king of Naples out in 1860
c: The pope refused to lead a war against Catholic Austria in 1848 | Austria ruled Lombardy and Venetia and fought to keep them | That republic lasted a few months in 1849, and the pope had fled from it
e: He lost his lands and called himself a prisoner in the Vatican | Austria lost Lombardy in 1859 and Venetia in 1866 | It was a single kingdom governed from one capital

# the unification of Germany
d: That assembly offered a crown in 1849, and the Prussian king refused it | The Confederation was set up in 1815, and Prussia broke it up in 1866 | Austria was shut out of the new empire
c: The princes kept their thrones, and the Parliament had failed in 1849 | Prussia drove Austria out of German affairs in 1866 | It was settled by war and by agreement among the princes
e: Austria was left outside the new empire | France lost them to Germany and wanted them back | Germany was now the strongest state on the continent

# the Berlin Conference
d: They spoke against the slave trade, and meanwhile they set the rules for taking Africa | The Balkans were the subject of another meeting in Berlin, in 1878 | No African ruler was invited to Berlin
c: Rulers had signed treaties with Europeans, but the conference was called by Bismarck to manage European rivals | That was found in the 1490s | Britain meant to keep its colonies and gain more
e: By 1914 only Ethiopia and Liberia were independent | They moved inland faster than before | Lines were drawn on maps in Europe and cut across many peoples

# the Dreyfus Affair
d: Dreyfus was a French officer accused of spying for Germany | That was General Boulanger, in the 1880s | He was innocent. The real spy was Major Esterhazy, whom the army protected
c: The quarrel was about one man's guilt and the honor of the army | Germany did not ask for a trial | Many socialists stayed out of the case at first
e: Both lost influence, and church and state were separated in 1905 | The monarchists lost ground, and the Republic came out stronger | It was beaten in this case but did not go away

# the new imperialism
d: That happened in the early 1800s | That describes the earlier period, before about 1870 | China was forced to open ports and grant rights, but it was not divided into colonies
c: Industry was growing and wanted markets, and few rulers invited conquest | Those belong to the voyages of the 1400s | Rivalry between the powers became sharper after 1871
e: Quarrels over Africa made the powers more suspicious, and navies grew | They were ruled as subjects, with few rights | Colonies far away made navies more important

# the Russian Revolution of 1905
d: That was in 1917. In 1905 he kept his throne | Those were the Decembrists, in 1825 | Serfdom had already ended, in 1861
c: Russia lost that war, and defeat was what shook people's faith | There was no Duma yet. It was won by the revolution | Lenin seized power in October 1917, twelve years later
e: He kept his throne for another twelve years | Its powers were small, and the tsar sent it home when it displeased him | It moved closer to France and Britain

# the campaign for women's suffrage
d: They wanted the vote for themselves, and many backed it for working men too | Finland was first in Europe, in 1906, and others followed one by one over decades | They did all of these things
c: That law spoke of "male persons" and so shut women out by name | Most parties hung back or were divided | The church's leaders were mostly against it until 1919
e: No woman could vote for Parliament until 1918 | Many women who paid taxes had voted in town elections since 1869 | Men could vote at twenty-one and women only at thirty. That was made equal in 1928

# the assassination of Archduke Franz Ferdinand
d: The victim was the heir of Austria-Hungary | The shots were fired in Sarajevo, and the man killed was an Austrian archduke | A king of Serbia was murdered in 1903, by his own officers
c: Germany invaded Belgium a month after the murder | Russia saw itself as Serbia's protector | Austria had annexed Bosnia in 1908 and meant to keep it
e: Austria sent demands that were meant to be refused, and then declared war | Russia called up its army to support Serbia | Within six weeks they were at war

# the Battle of the Somme
d: That was the battle of Verdun, earlier in the same year | The line moved only a few miles, and the war went on for two more years | That was Tannenberg, in August 1914
c: That was an aim at Ypres in 1917 | It was still strong, as the attackers found | The Americans came in only in 1917
e: It held nearly all its ground until 1918 | Both sides stayed in their trenches until 1918 | They tried again in 1917, with much the same result

# the Bolshevik Revolution
d: That was the February Revolution, eight months earlier | Lenin was alive and led it. Stalin rose later | That was in Germany in November 1918, and it did not last
c: Russia was losing, and soldiers were leaving the front | The tsar had led Russia into the war and was already gone | Those decisions made the government hated and helped the Bolsheviks
e: Russia made peace at Brest-Litovsk in March 1918 | The Bolsheviks closed the elected assembly in January 1918 | The Whites lost the civil war, and the tsar had been shot

# the Treaty of Versailles
d: Germany lost land but stayed a single state | Germany lost land, had to pay and was kept out of the League at first | It lost its colonies and most of its fleet
c: He wanted a milder peace, but his partners wanted Germany to pay | Fighting ended by an armistice, before the Allies had entered Germany | Germany was not asked and called the terms a dictate
e: Most Germans of every party hated it | The limits on arms were soon broken, and the last foreign troops left in 1930 | France felt unsafe and kept a large army

# the founding of the League of Nations
d: It was open to many countries, and it had no troops | Having no army was its great weakness | A court for the Kaiser was planned but never met
c: That was Moscow's aim, and the League was meant to calm the world | It was France that feared Germany | The Senate refused to join even this League
e: The Senate voted against it, and the United States never joined | It had no army and could only protest | Germany joined in 1926 and the Soviet Union in 1934

# the March on Rome
d: They held only a few dozen seats. The king gave in to a threat | That was in 1920, and it frightened owners into backing the Fascists | That was the Beer Hall Putsch of 1923
c: Italians spoke of a "mutilated victory," and governments fell one after another | They won 35 of more than 500 seats | The king turned to Mussolini and not to the socialists
e: Mussolini crushed the socialists and banned their party | The king stayed on the throne until 1946 | Within a few years other parties were banned

# the German hyperinflation
d: It fell until a loaf cost billions of marks | The government printed more and more money | Local money was planned there, but the mark was replaced by a new German currency
c: That was in 1929, six years later | Germany had fallen behind, and France sent in troops for that reason | The strike in the Ruhr was called by the government, and the Nazis were a small party
e: Savings became worthless, and many blamed the Republic | Payments began again in 1924, after a new plan | Hitler tried in November 1923 and failed. He took office ten years later

# the Great Depression
d: It crossed the ocean quickly, because Europe had borrowed American money | It was the opposite of a boom | Some banks were taken over, but this was a response and not the event itself
c: Reparations were imposed on Germany, and American tariffs went up | Trade and farm prices were falling | Such spending came later, as a remedy
e: They lost votes to the extremes | Tariffs went up, and trade fell by more than half | Germany's leaders cut spending and raised taxes, and unemployment climbed

# the collectivization of Soviet agriculture
d: Some leaving was allowed for a few weeks in 1930. Then the pressure began again | That is closer to what the Bolsheviks allowed in 1917 | That was the Virgin Lands plan, in the 1950s
c: Many peasants killed their animals to keep them from the state | Lenin's policy had let peasants farm and sell for themselves | Grain supplies had fallen short in 1927 and 1928
e: Farm output fell, and millions of people starved | The aim was to buy machines and build industry at home | Private plots were tiny. Collective farms were the rule

# the New Economic Policy
d: That was War Communism, the policy that it replaced | The state kept the largest firms, the banks and foreign trade | Those were the Five-Year Plans, from 1928
c: The cities had emptied for lack of food | Foreign firms had lost their property | Stalin was not yet in charge, and faster growth was his reason for ending the policy
e: The famine of 1921 and 1922 passed, and farming recovered | Small trade was made legal again in that year | The party gave ground on trade and tightened its hold on politics

# the Great Purge
d: Most of the victims were Soviet citizens, and many were loyal communists | The tsar and his family were shot in July 1918, long before | Most of the Old Bolsheviks were shot or sent to camps
c: There was no such coup. The army's leaders were accused of planning one | Trotsky had been expelled in 1929 and was murdered in Mexico in 1940 | The West had no part in it, and the purge made it doubt Soviet strength
e: That lack of commanders helps to explain the defeats of 1941 | After the purge he had no rivals left | Its head was replaced, but the police and the camps remained

# the appointment of Hitler as chancellor
d: That was in 1923, and it failed | The Nazis never won a majority in a free election. Their best was 37 percent | President Hindenburg gave him the office
c: The Nazis won under 3 percent of the vote in 1928, when times were good | Communists and Nazis were bitter enemies | He came to power by appointment, not by a coup or at the Allies' wish
e: Other parties were banned within six months | The party became the only one allowed | The army swore an oath to him in 1934

# the Nuremberg Laws
d: The star was ordered in 1941, and the ghettos were set up in occupied Poland | Deportations to the camps began six years later | That was Kristallnacht, in November 1938
c: The war began in 1939, four years after the laws | The laws came from the Nazi leadership | That was in November 1938, and it was used as the excuse for Kristallnacht
e: The laws took citizenship away from them | The laws opened the way to worse | They had been shut out of the civil service in 1933

# the Spanish Civil War
d: The rebels won in 1939, and the Republic fell | France did not invade. The enemy was Spain's own government | The Soviet Union sent help to the Republic, but Franco won
c: The king had left in 1931, when Spain became a republic | France stayed out of the war | They refused to sell it arms, and that helped Franco
e: Franco stayed out, though he sent volunteers to fight in Russia | That came only after Franco died in 1975 | Franco was a strong enemy of communism and ruled until 1975

# the Munich Agreement
d: They gave way on just that point | Austria had been taken in March 1938, without any agreement | Colonies were not part of it
c: Both feared that they were not ready for war | Moscow had offered to act with France, and it was not invited to Munich | The Czechs were not even asked
e: He marched into Prague in March 1939 | They declared war a year later, over Poland | It lasted less than six months

# the Nazi-Soviet Pact
d: They promised only not to fight each other. Stalin did not declare war on the West | That was the Anti-Comintern Pact of 1936 and 1937 | That was in 1934, and Hitler broke it
c: The two had been open enemies. This was a bargain, not a friendship | The three had talked that summer and could not agree | It was the East that he offered to share
e: Germany attacked in June 1941, almost two years later | They kept it and declared war on Germany | It stayed out and took its share of Poland and the Baltic

# the Wannsee Conference
d: That was agreed by the Allies in the last years of the war | Such plans had been dropped by then. The minutes speak of murder | The camps grew, and new ones were built for killing
c: The camps were found in 1944 and 1945 | Italy and Hungary held back at this time, and Germany pressed them | That came a year later, in the winter of 1943
e: 1942 was the worst year of the killing | They had been forbidden to leave since October 1941 | The Red Cross was kept from seeing them

# the Battle of Stalingrad
d: It began that way, but it was the German army that was trapped | The Germans were pushed back from Moscow a year earlier, in December 1941 | That was El Alamein, in the autumn of 1942
c: In 1942 the Soviet Union was fighting to survive, not planning to invade | Leningrad lies far to the north and was already under siege | The landing in France came in June 1944
e: It had to retreat from the Caucasus | The Soviet Union went on to Berlin | After this battle it was mostly pushed back

# the D-Day landings
d: The Allies invaded Italy in 1943. D-Day was in 1944 | Norway stayed occupied until the end of the war | That was the Battle of the Bulge, in December 1944
c: Stalin had been asking for it since 1941 | The landings came first, and the defenders fought hard | German forces in Italy fought on until May 1945
e: Hitler refused any peace, and the Allies would not make a separate one | It began a huge attack two weeks later | They held the beaches and reached Paris in August

# the Yalta Conference
d: That was Potsdam, in the summer of 1945 | That was the Atlantic Charter, in 1941 | That was agreed at Tehran, in 1943
c: Germany surrendered three months later, to all the Allies | That was in August, after Yalta | He wanted friendly governments there and had troops in place
e: Stalin promised them and did not keep his word | It was divided into four zones | They were rivals within two years

# the fall of France
d: That was the hope behind the line. The Germans went around it | That was the Battle of Britain, a few months later | Italy joined in late and gained a few miles
c: It was the Germans who came through the Ardennes | A British army was there. It escaped from Dunkirk | France had as many tanks, and some were better. It used them badly
e: Marshal Pétain's government asked for peace and stayed in France, at Vichy | The south was left unoccupied until 1942 | Churchill refused to make peace, and Britain fought on

# the Marshall Plan
d: Troops came under NATO. This was money and goods | That was the Dawes Plan, in the 1920s | Moscow offered little and took goods out of these countries
c: Governments in the West feared Soviet power and looked to Washington | Moscow turned the aid down and told its allies to do the same | It was not rearmed until 1955
e: Its trade with the United States grew | They lost ground and were kept out of government | Moscow made its allies refuse the aid

# the founding of NATO
d: That was the Warsaw Pact, in 1955 | That was the Coal and Steel Community, in 1951 | That was the United Nations, in 1945
c: That was in 1953. Its first atomic test came some months after the treaty | That war began in 1950 and made the alliance stronger | West Germany got an army and joined NATO only in 1955
e: They stayed for the rest of the Cold War | Soviet troops remained until the 1990s | They kept them and placed them under a joint command

# the Hungarian uprising
d: Moscow sent tanks when Hungary said that it would leave | There was no such election until 1990 | The workers of East Germany rose in 1953, three years earlier
c: Stalin made no such promise and had died in 1953 | Radio broadcasts raised hopes, but NATO had promised nothing | Hungary opened that border in 1989
e: Hungary stayed in the bloc until 1989 and joined NATO in 1999 | They came in 1989 and 1990 | The West protested and took in refugees

# the Treaty of Rome
d: A European army was voted down by France in 1954 | The states kept their own parliaments and governments | That was the treaty of 1951. This one covered trade in general
c: Moscow was against the plan and made no such offer | Britain did not lead. It stayed out until 1973 | The wish was to tie it in
e: They were removed step by step | West Germany was one of the six founding members | Britain did not join at first

# the building of the Berlin Wall
d: That was the blockade of 1948 and 1949 | It was the East that wanted to stop people from leaving | Western troops stayed in their sectors
c: The West had no plan to invade, whatever the East German press said | The movement was all the other way | Soviet troops stayed and backed the decision
e: They lost it for twenty-eight years | West Berlin remained a western island inside East Germany | It became harder to cross than before

# the Prague Spring
d: Dubček promised to stay in the pact. He wanted reform inside communism | That was the Velvet Revolution of 1989 | People protested, but the troops stayed for more than twenty years
c: It sent half a million soldiers in | The economy was doing badly, and that was one reason for reform | NATO made no offer, and the reformers did not ask for one
e: Other parties were allowed only after 1989 | It put an end to the reforms | The Warsaw Pact carried out the invasion and lasted until 1991

# the rise of Solidarity
d: It began among workers in the shipyard at Gdańsk | The union was Polish. East Germany had no free unions | The church supported it but did not run it
c: The government had raised the price of meat | Moscow was alarmed by a union that the party did not control | Those came in 1989, and Solidarity won them
e: About ten million Poles joined the union instead | Moscow pressed Poland to act, and Polish generals declared martial law in 1981 | Poland stayed in the pact until 1991

# the fall of the Berlin Wall
d: The wall belonged to East Germany, which had built it to keep people in | East Germany opened it, and Soviet troops stayed in their barracks | The wall was open for good
c: NATO did nothing of the kind | Soviet troops never held West Berlin | There was none. A confused announcement on television sent people to the gates
e: Gorbachev let events run and sent no troops | It joined West Germany in October 1990 | The Warsaw Pact lost its members and was dissolved in 1991

# the Maastricht Treaty
d: The coal and steel treaty was signed by six states in 1951 | They joined from 2004 on, after long talks | Defense was left mainly to the states and to NATO
c: The Cold War had just ended | The aim was to hold Germany close | Britain won the right to stay out of the currency
e: Most of them removed such controls | New members kept joining, and by 2007 there were twenty-seven | Twelve countries began to use euro notes in 2002

# the independence of Algeria
d: In 1945 French forces shot thousands of protesters there | Britain left India in 1947 | France won battles but could not end the war
c: The settlers wanted Algeria to stay French | Washington disliked the war but made no such threat | No Soviet army came to North Africa
e: Nearly all of the settlers left | It fell in 1958 over this war, and de Gaulle founded the Fifth | Algeria has stayed independent

# the dissolution of the Soviet Union
d: Nobody conquered it. It fell apart from within | The Baltic states broke away first, and control was slipping | The pact had already been dissolved
c: No foreign army invaded | The economy was shrinking, and shops were empty | His reforms had loosened control. The plotters of the coup were the ones who wanted to turn back
e: Russia and the United States cut their weapons | It was banned or lost power in most of them | A loose commonwealth was formed, but the states stayed separate
"""

NOTES = history(_BLOCKS)


def note(name, kind, wrong):
    """The note on one wrong answer of a development."""
    return NOTES[name][kind][WRONG[name][kind].index(wrong)] + "."
