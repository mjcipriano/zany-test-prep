"""Question families for AP World History: Modern.

Built like apush_gen: each topic is a table of developments

    name | year | what it was | what led to it | what followed | group

from which identification, cause, effect and chronology questions are made.
Each unit also has one short secondary-source passage written for this app.
"""
from __future__ import annotations

from .ap_core import Item, passage, text
from .notes_world import NOTES, note  # noqa: F401  (NOTES is read by review_units)
from .teaching_ap import card
from .wrong_world import WRONG

TOPICS = {}     # skill id -> (unit number, title, [entries])
CARDS = {}
TITLES = {}


def _cap(s):
    return s[0].upper() + s[1:]


def _topic(skill, unit, title, intro, block):
    rows = []
    for line in block.strip().splitlines():
        p = [x.strip() for x in line.split("|")]
        assert len(p) == 6 and all(p), line
        rows.append((p[0], int(p[1]) if p[1] != "-" else None, p[2], p[3], p[4], p[5]))
    assert len(rows) >= 8, skill
    TOPICS[skill] = (unit, title, rows)
    TITLES[skill] = title
    note = lambda e: f"{_cap(e[0])}{f' ({e[1]})' if e[1] else ''}: {e[2]}"
    first = rows[0]
    CARDS[skill] = card(title, intro, [note(e) for e in rows[:4]],
                        f"Cause and effect: {first[3].rstrip('.')} → {first[0]} → {first[4].rstrip('.')}.",
                        ("More developments to know", "Place each in time and connect it to what came before and after.",
                         [note(e) for e in rows[4:8]]))


def _when(e):
    return f" ({e[1]})" if e[1] else ""


def _names(rng, skill, entry, near):
    """Wrong options for a question answered by a development's name: other
    developments of the same unit from a different group. ``near`` keeps to
    the question's own topic, where the developments are closest in subject."""
    unit, _, rows = TOPICS[skill]
    own = [e for e in rows if e[5] != entry[5]]
    rest = [e for s, (u, _, es) in TOPICS.items() if u == unit and s != skill for e in es if e[5] != entry[5]]
    rng.shuffle(own)
    rng.shuffle(rest)
    pool = own + rest if near else rest + own
    names = []
    for e in pool:
        if e[0] != entry[0] and e[0] not in names:
            names.append(e[0])
    return names[:4]


def _wrong(rng, entry, kind):
    """The three wrong answers written for this development, in random order, each with its own note."""
    opts = list(WRONG[entry[0]][kind])
    rng.shuffle(opts)
    return [(w, note(entry[0], kind, w)) for w in opts]


def _about(name):
    """What a development was, as the note on its name offered as a wrong answer."""
    e = next(e for _, _, es in TOPICS.values() for e in es if e[0] == name)
    return f"{_cap(name)}{_when(e)}: {e[2]}"


def _apart(e, right, first):
    """How far a dated development lies from the one asked for."""
    n = abs(e[1] - right[1])
    return f"{_cap(e[0])} ({e[1]}) came {n} year{'s' if n != 1 else ''} {'after' if first else 'before'} {right[0]} ({right[1]})."


def _misplaced(order):
    """The first pair of neighbors that a wrong sequence has the wrong way round."""
    a, b = next((a, b) for a, b in zip(order, order[1:]) if a[1] > b[1])
    return f"{_cap(b[0])} ({b[1]}) came before {a[0]} ({a[1]})."


def _make(skill):
    unit, title, entries = TOPICS[skill]
    dated = [e for e in entries if e[1] and not any(ch.isdigit() for ch in e[0])]
    tags = ["world_history", f"unit_{unit}"]

    def wh_identify(rng, d):
        e = rng.choice(entries)
        if d == "hard" or (d == "medium" and rng.random() < 0.5):
            return text(rng, f"Which statement best describes {e[0]}?", e[2].rstrip("."), _wrong(rng, e, "d"),
                        sub="identification", tags=tags + ["identification"], why=f"{_cap(e[0])}{_when(e)}: {e[2]}")
        wrong = _names(rng, skill, e, near=(d != "easy"))
        return text(rng, f"{e[2]} Which development does this describe?", _cap(e[0]),
                    [(_cap(w), _about(w)) for w in wrong],
                    sub="identification", tags=tags + ["identification"], why=f"The description fits {e[0]}{_when(e)}.")

    def wh_effect(rng, d):
        e = rng.choice(entries)
        return text(rng, f"Which of the following was a direct result of {e[0]}?", e[4], _wrong(rng, e, "e"),
                    sub="causation", tags=tags + ["effects"], why=f"{_cap(e[0])}{_when(e)}: {e[2]} What followed: {e[4]}.")

    def wh_cause(rng, d):
        e = rng.choice(entries)
        return text(rng, f"Which of the following most directly contributed to {e[0]}?", e[3], _wrong(rng, e, "c"),
                    sub="causation", tags=tags + ["causes"], why=f"{_cap(e[0])}{_when(e)}: {e[2]} What lay behind it: {e[3]}.")

    def wh_chronology(rng, d):
        # Easy asks for the earliest of four developments, and the answer stands
        # clear of the rest. Medium asks for the earliest or the latest and the
        # answer has a close rival. Hard asks for the whole order.
        first = d == "easy" or (d == "medium" and rng.random() < 0.5)
        found = []
        for _ in range(300):
            picks = rng.sample(dated, 3 if d == "hard" else 4)
            years = sorted(e[1] for e in picks)
            if len(set(years)) != len(years):
                continue
            found.append((years[1] - years[0] if first else years[-1] - years[-2], len(found), picks))
            if d == "hard" or len(found) == min(5, max(1, len(dated) - 4)):
                break
        if d != "hard" and found:      # of up to five draws: the widest gap (easy) or the narrowest (medium)
            picks = (max if d == "easy" else min)(found)[2]
        picks.sort(key=lambda e: e[1])
        listing = "; ".join(f"{_cap(e[0])}, {e[1]}" for e in picks)
        if d == "hard":
            order = lambda es: " → ".join(_cap(e[0]) for e in es)
            a, b, c = picks
            wrong = [(order(x), _misplaced(x)) for x in ([b, a, c], [a, c, b], [c, b, a], [b, c, a], [c, a, b])]
            rng.shuffle(wrong)
            return text(rng, "Which sequence places these developments in the correct chronological order, from earliest "
                             "to latest?", order(picks), wrong[:4],
                        sub="chronology", tags=tags + ["chronology"], why=f"In order: {listing}.")
        right = picks[0] if first else picks[-1]
        shown = sorted(picks, key=lambda e: e[0])
        return text(rng, f"Which of these developments occurred {'earliest' if first else 'latest'}? "
                         + "; ".join(_cap(e[0]) for e in shown) + ".", _cap(right[0]),
                    [(_cap(e[0]), _apart(e, right, first)) for e in picks if e is not right],
                    sub="chronology", tags=tags + ["chronology"], why=f"In order: {listing}.")

    for fn in (wh_identify, wh_effect, wh_cause, wh_chronology):
        fn.__doc__ = f"{fn.__name__} for {title}"
    return [wh_identify, wh_effect, wh_cause, wh_chronology]


# --------------------------------------------------------------------------- the developments

_topic("wh_tapestry", 1, "The Global Tapestry", "Between about 1200 and 1450, states on every continent grew by "
       "building on older traditions: Confucian bureaucracy in China, Islam across Afro-Eurasia, tribute and labor "
       "systems in the Americas.", """
the founding of the Delhi Sultanate | 1206 | Turkic Muslim rulers established a state that governed much of northern India. | The conquests of Turkic armies from Central Asia in northern India | Islam gained a lasting political and cultural presence in South Asia | south_asia
the rise of the Mali Empire | 1235 | A West African state grew wealthy by controlling the gold and salt trade across the Sahara. | Control of caravan routes and tribute in gold | Timbuktu became a center of trade and Islamic learning | africa
the founding of Tenochtitlan | 1325 | The Mexica built an island capital that became the center of a tribute empire in central Mexico. | The migration of the Mexica into the Valley of Mexico | Conquered peoples paid tribute in goods and labor to the Aztec state | americas
the founding of the Ming dynasty | 1368 | A Chinese dynasty replaced Mongol rule and restored the civil service examinations. | Rebellions against the weakening Yuan dynasty of the Mongols | Confucian government and examinations were restored in China | east_asia
the expansion of the Inca Empire | 1438 | A state in the Andes grew rapidly by conquest and bound its territory together with roads and a labor tax. | The military campaigns of the ruler Pachacuti | Subjects owed labor through the mit'a system on roads, farms and buildings | americas
the commercial growth of Song China | - | China's economy expanded through new rice strains, paper money, and iron and porcelain production. | The introduction of fast-ripening Champa rice and improved canals | China's population doubled and its cities became some of the world's largest | east_asia
the spread of Neo-Confucianism | - | A revived form of Confucian thought absorbed ideas from Buddhism and Daoism and shaped East Asian society. | Scholars' efforts to answer the appeal of Buddhism in China | Its emphasis on hierarchy reinforced patriarchal family life in China, Korea and Japan | east_asia
the growth of Great Zimbabwe | - | A southern African kingdom built massive stone enclosures and traded gold to the Swahili coast. | Wealth from cattle and from gold exported through Indian Ocean ports | Southern Africa was linked to the trade of the Indian Ocean | africa
the development of feudalism in Europe | - | A decentralized system bound lords and vassals through grants of land in return for military service. | The absence of strong central governments after the collapse of earlier empires | Power in Europe was divided among local nobles | europe
the rise of the Sufi orders | - | Mystical Muslim brotherhoods emphasized personal devotion and adapted to local customs. | A desire for direct, personal experience of God | Islam spread widely in South Asia, Southeast Asia and Africa | south_asia
""")

_topic("wh_exchange", 2, "Networks of Exchange", "The Silk Roads, the Indian Ocean and the trans-Saharan routes tied "
       "Afro-Eurasia together. Goods, religions, technologies and diseases all moved along them, and the Mongols made "
       "overland travel safer than it had ever been.", """
the unification of the Mongols under Chinggis Khan | 1206 | A leader united the nomadic peoples of the steppe and began conquests across Eurasia. | The military skill of steppe cavalry and a leader's ability to unite rival clans | The largest land empire in history was created | mongols
the Mongol sack of Baghdad | 1258 | Mongol armies destroyed the capital of the Abbasid Caliphate. | Mongol expansion into Southwest Asia | The Abbasid Caliphate came to an end | mongols
the travels of Marco Polo | 1271 | A Venetian merchant journeyed to the court of Kublai Khan and later described Asia to Europeans. | The safety of overland routes under Mongol rule | European interest in the wealth of Asia grew | travelers
the pilgrimage of Mansa Musa | 1324 | The ruler of Mali traveled to Mecca with so much gold that he disrupted prices in Cairo. | The wealth of Mali and its ruler's devotion to Islam | Mali's riches became known across the Mediterranean world | travelers
the travels of Ibn Battuta | 1325 | A Moroccan scholar journeyed for decades through the Muslim world from West Africa to China. | The shared faith, law and trade networks of Dar al-Islam | His account recorded the unity and variety of Muslim societies | travelers
the spread of the Black Death | 1347 | An epidemic of plague killed a third or more of the people in much of Europe and the Middle East. | The movement of merchants and armies along trade routes | Labor shortages raised wages and weakened serfdom in western Europe | disease
the voyages of Zheng He | 1405 | Huge Ming fleets sailed through the Indian Ocean as far as East Africa. | The Ming emperor's wish to display Chinese power and collect tribute | China's court ended the voyages and turned away from the sea | sea
the growth of Indian Ocean trade | - | Merchants used the monsoon winds to carry bulk goods between East Africa, Arabia, India and Southeast Asia. | Knowledge of the monsoon winds and improved ships such as the dhow | Trading city-states such as Kilwa and Malacca prospered | sea
the expansion of trans-Saharan trade | - | Camel caravans carried gold, salt and enslaved people across the desert. | The spread of the camel as a pack animal | West African states such as Mali grew wealthy and adopted Islam | sahara
the spread of gunpowder and paper westward | - | Chinese technologies passed across Asia to the Islamic world and later to Europe. | Contacts across Asia through trade and war, including Mongol conquests | Warfare and record keeping were transformed across Eurasia | mongols
""")

_topic("wh_empires", 3, "Empires Expand", "From 1450 to 1750, rulers used gunpowder weapons to build large land empires "
       "across Eurasia.", """
the Ottoman conquest of Constantinople | 1453 | Ottoman forces captured the Byzantine capital using heavy cannon. | The Ottomans' use of gunpowder artillery against the city's walls | The Byzantine Empire ended and Istanbul became the Ottoman capital | ottoman
the rise of the Songhai Empire | 1464 | A West African state under Sunni Ali expanded along the Niger and replaced Mali as the region's leading power. | The decline of Mali and control of trans-Saharan trade | Songhai became one of the largest empires in African history | africa
the founding of the Safavid Empire | 1501 | A dynasty in Persia made Shia Islam the religion of its state. | The rise of a militant Shia religious order under Ismail | Persia became a Shia state in lasting rivalry with the Sunni Ottomans | safavid
the founding of the Mughal Empire | 1526 | Babur's army, using firearms, defeated the Delhi Sultanate and began a new dynasty in India. | An invasion of northern India by a Central Asian prince with gunpowder weapons | A Muslim dynasty ruled a largely Hindu population in South Asia | mughal
the crowning of Ivan IV as tsar | 1547 | The ruler of Moscow took an imperial title and began expanding east and south. | The growth of Moscow's power after the end of Mongol control | Russia began its expansion across Siberia | russia
the founding of the Tokugawa shogunate | 1603 | A military government unified Japan and brought the regional lords under its control. | Victory in the civil wars among Japan's warlords | Japan had more than two centuries of internal peace | east_asia
the Qing conquest of China | 1644 | The Manchu took Beijing and founded China's last imperial dynasty. | Peasant rebellions and the collapse of the Ming government | A Manchu minority ruled China and expanded its borders | east_asia
the use of the devshirme system | - | The Ottomans took Christian boys from the Balkans to be trained as soldiers and officials. | The sultans' need for loyal troops and administrators | The Janissaries became an elite infantry force loyal to the sultan | ottoman
the collection of taxes through zamindars | - | The Mughals relied on local landholders to collect revenue from peasants. | The need to draw revenue from a vast agricultural empire | Local elites gained power as intermediaries of the Mughal state | mughal
""")

_topic("wh_belief", 3, "Rulers & Belief Systems", "Rulers legitimized their power through religion, art and monumental "
       "building, and religious divisions reshaped both Christian Europe and the Islamic world.", """
the Battle of Chaldiran | 1514 | Ottoman forces with firearms defeated the Safavids. | Rivalry between the Sunni Ottomans and the Shia Safavids | The border between the two empires, and between Sunni and Shia lands, hardened | islam
the Protestant Reformation | 1517 | Martin Luther's challenge to the sale of indulgences split Western Christianity. | Criticism of corruption in the Catholic Church, spread by the printing press | Religious wars divided Europe for more than a century | christianity
the Council of Trent | 1545 | Catholic leaders met to reaffirm doctrine and reform abuses. | The need to respond to the spread of Protestantism | The Catholic Reformation renewed the Church and promoted missionary orders | christianity
the reign of Akbar | 1556 | A Mughal emperor practiced religious tolerance and brought Hindus into his government. | The need to rule a largely Hindu population peacefully | The Mughal Empire reached a period of stability and prosperity | south_asia
the building of the Taj Mahal | 1632 | A Mughal emperor commissioned a monumental tomb blending Persian, Islamic and Indian styles. | A ruler's wish to display power and devotion through architecture | The tomb became a symbol of Mughal wealth and power | south_asia
the personal rule of Louis XIV | 1661 | A French king governed as an absolute monarch and drew the nobility to his palace at Versailles. | The belief in the divine right of kings | Royal power in France was centralized at the expense of the nobles | europe
the westernizing reforms of Peter the Great | 1698 | A Russian tsar reorganized his army and government on western European models. | A tsar's travels in western Europe and his wish to strengthen Russia | Russia became a major European power with a new capital at St. Petersburg | europe
the rise of Sikhism | - | A new faith in the Punjab drew on both Hindu and Muslim ideas and taught the equality of believers. | Interaction between Hinduism and Islam in northern India | A distinct religious community developed in South Asia | south_asia
the use of the divine right of kings | - | European monarchs claimed that their authority came directly from God. | Monarchs' efforts to justify power over nobles and the Church | Absolute monarchies developed in France and elsewhere | europe
""")

_topic("wh_exploration", 4, "Exploration & the Columbian Exchange", "New ships and navigational tools carried Europeans "
       "across the oceans after 1450. The linking of the hemispheres moved crops, animals, people and diseases on a "
       "scale never seen before.", """
the first voyage of Columbus | 1492 | A Spanish-sponsored expedition seeking Asia reached the Caribbean. | The search for a new sea route to the trade and riches of Asia | Sustained contact between the Eastern and Western Hemispheres began | spain
the Treaty of Tordesillas | 1494 | Spain and Portugal divided newly encountered lands along a line in the Atlantic. | Rival Spanish and Portuguese claims to lands across the ocean | Portugal claimed Brazil while Spain claimed most of the Americas | spain
the voyage of Vasco da Gama | 1498 | A Portuguese fleet sailed around Africa to India. | Portuguese advances in shipbuilding and navigation along the African coast | Portugal built a trading-post empire in the Indian Ocean | portugal
the expedition of Magellan | 1519 | A Spanish fleet completed the first voyage around the world. | Spain's search for a westward route to the Spice Islands | Europeans confirmed the size of the Pacific and the globe | spain
the Spanish conquest of the Aztec Empire | 1521 | Cortés and his Native allies captured Tenochtitlan. | Epidemic disease and alliances with peoples who resented Aztec rule | Spain established the colony of New Spain | conquest
the Spanish conquest of the Inca Empire | 1532 | Pizarro seized the Inca ruler and took control of the Andes. | Civil war and smallpox that weakened the Inca state | Spain gained the silver of the Andes | conquest
the opening of the Potosí mines | 1545 | Spain began extracting vast amounts of silver from a mountain in the Andes using forced Native labor. | The discovery of rich silver ore in the Andes | American silver flowed to Europe and China, fueling global trade | silver
the Manila galleon trade | 1565 | Spanish ships carried American silver across the Pacific to exchange for Chinese goods. | China's demand for silver and Spain's base in the Philippines | A truly global network of trade was completed | silver
the Columbian Exchange | - | Plants, animals and diseases moved between the Americas and Afro-Eurasia. | Regular voyages between the hemispheres after 1492 | Native American populations collapsed from disease while new crops raised populations elsewhere | biology
the development of the caravel | - | A small, maneuverable ship used triangular sails, sometimes with square ones, at sea. | The joining of Mediterranean triangular sails with Atlantic boatbuilding | Portuguese sailors explored the coast of Africa and the Atlantic | portugal
""")

_topic("wh_colonial", 4, "Colonial Economies & Societies", "Maritime empires ran on coerced labor and on trade organized "
       "for the benefit of the home country. Their societies ranked people by ancestry, and those they ruled resisted.", """
the founding of the British East India Company | 1600 | English merchants pooled capital in a chartered company to trade with Asia. | Investors' wish to share the risks and profits of long-distance trade | The company came to control trade and, later, territory in India | companies
the founding of the Dutch East India Company | 1602 | Dutch investors formed a joint-stock company with the power to make war and treaties. | Dutch efforts to break into the spice trade | The Dutch dominated the trade of the Spice Islands | companies
the closing of Japan to most foreigners | 1635 | The Tokugawa government banned most foreign trade and forbade Japanese to travel abroad. | Fear that Christianity and foreign influence threatened the shogun's control | Japan's contact with Europeans was limited to a small Dutch trading post | resistance
the Pueblo Revolt | 1680 | Native peoples of New Mexico drove out the Spanish for more than a decade. | Spanish demands for labor and suppression of Native religion | Spain gave up the encomienda there and tolerated more Native religion | resistance
the encomienda system | - | Spanish settlers were granted the labor and tribute of Native communities. | Spain's wish to reward conquerors and control Native labor | Native peoples were exploited and their numbers fell sharply | labor
the Atlantic slave trade | - | Millions of Africans were shipped across the ocean to work on plantations. | The demand for labor on sugar plantations after Native populations declined | African societies lost population and the Americas gained a large African diaspora | labor
the growth of sugar plantations | - | Large estates in Brazil and the Caribbean produced sugar for export with enslaved labor. | European demand for sugar and the suitability of tropical colonies | The Caribbean became dependent on enslaved African labor | labor
the policy of mercantilism | - | Governments sought wealth by exporting more than they imported and by controlling colonial trade. | The belief that the world's wealth was fixed and measured in gold and silver | Colonies were required to trade mainly with their home countries | companies
the casta system | - | Spanish colonies ranked people by their European, Native and African ancestry. | The mixing of peoples in Spanish America and efforts to preserve Spanish privilege | People born in Spain held the highest offices in the colonies | society
the formation of Maroon communities | - | People who escaped slavery built independent settlements in remote areas. | Resistance to enslavement on plantations | Some communities forced colonial governments to recognize their freedom | resistance
""")

_topic("wh_revolutions", 5, "Political Revolutions & Nationalism", "Enlightenment ideas about rights and consent "
       "inspired revolutions around the Atlantic. Nationalism then redrew the map of Europe.", """
the American Declaration of Independence | 1776 | Thirteen British colonies announced their separation, appealing to natural rights. | Colonial opposition to British taxes and Enlightenment ideas about government by consent | A republic was founded that influenced later revolutions | atlantic
the French Revolution | 1789 | The French overthrew their absolute monarchy and proclaimed the rights of man and the citizen. | Financial crisis, social inequality and Enlightenment ideas | Ideas of popular sovereignty and nationalism spread across Europe | atlantic
the Haitian Revolution | 1791 | Enslaved people in a French colony rose up and created an independent state. | The brutality of plantation slavery and the example of the French Revolution | An independent Black-led state was founded and slavery was abolished there | atlantic
the independence wars of Simón Bolívar | 1810 | Creole leaders fought to free northern South America from Spanish rule. | Creole resentment of rule by officials born in Spain | Independent republics replaced Spanish colonies | atlantic
the British abolition of slavery | 1833 | Parliament ended slavery throughout most of the British Empire. | Campaigns by abolitionists and resistance by enslaved people | Slavery ended in British colonies, and pressure grew on other countries | reform
the unification of Italy | 1861 | Separate states of the peninsula were joined into one kingdom. | Nationalist movements and the diplomacy of Piedmont-Sardinia | A new nation-state appeared in southern Europe | nationalism
the unification of Germany | 1871 | Prussia united the German states into an empire after a series of wars. | Bismarck's diplomacy and wars against Denmark, Austria and France | A powerful new state upset the balance of power in Europe | nationalism
the Enlightenment | - | Thinkers applied reason to government and society and questioned traditional authority. | The methods of the Scientific Revolution applied to human affairs | Ideas of natural rights and the social contract inspired revolutions | ideas
the rise of nationalism | - | People came to see themselves as members of nations that deserved their own states. | The French Revolution and shared language, history and culture | Empires faced demands for independence and unification | nationalism
the spread of liberalism | - | Reformers called for constitutions, elected parliaments and individual rights. | Enlightenment thought and the growth of the middle class | Monarchs faced pressure to accept limits on their power | ideas
""")

_topic("wh_industrial", 5, "The Industrial Revolution", "Machines powered by coal changed how goods were made, where "
       "people lived and which countries held power. States that did not industrialize fell behind those that did.", """
James Watt's improved steam engine | 1769 | A more efficient engine made steam power practical for factories as well as mines. | The need to pump water from coal mines and Britain's supply of coal | Factories no longer had to be built beside rivers | technology
the opening of the Liverpool and Manchester Railway | 1830 | The first railway to rely on steam locomotives linked a port with a factory city. | The need to move raw materials and goods cheaply | Railways spread rapidly and lowered the cost of transport | technology
the Tanzimat reforms | 1839 | The Ottoman government modernized its army, laws and schools on European models. | Military defeats and the wish to strengthen the Ottoman state | Reform met resistance and failed to stop Ottoman decline | reform
the publication of The Communist Manifesto | 1848 | Marx and Engels called on workers to overthrow capitalism. | The harsh conditions of industrial workers | Socialist and communist movements grew in industrial countries | responses
the Self-Strengthening Movement | 1861 | Qing officials tried to adopt Western military technology while preserving Confucian values. | China's defeats in the Opium Wars | Limited reforms failed to prevent further defeats | reform
the Meiji Restoration | 1868 | Japan's new government abolished feudalism and rapidly industrialized. | The arrival of American warships and the fall of the Tokugawa shogunate | Japan became an industrial and imperial power | reform
the start of industrialization in Britain | - | Textile production moved from homes to factories using machines. | Britain's coal, capital, colonies and agricultural improvements | Cities grew rapidly and a new working class formed | technology
the rise of the factory system | - | Workers gathered in large buildings to tend machines for wages. | The invention of machines too large and costly for homes | Workers faced long hours, low pay and unsafe conditions | responses
the growth of labor unions | - | Workers organized to bargain for better wages and conditions. | Low pay and dangerous conditions in factories and mines | Governments gradually passed laws limiting hours and child labor | responses
the second industrial revolution | - | Steel, chemicals and electricity transformed industry in the late nineteenth century. | New processes such as the Bessemer method and advances in science | Germany and the United States grew into industrial rivals of Britain | technology
""")

_topic("wh_imperialism", 6, "Imperialism", "Industrial states used their new power to take colonies across Africa and "
       "Asia, seeking raw materials, markets and prestige, and justifying conquest with claims of racial superiority.", """
the First Opium War | 1839 | Britain defeated China after China tried to stop the trade in an addictive drug. | China's attempt to halt British sales of opium | China was forced to open ports and cede Hong Kong | asia
the Indian Rebellion | 1857 | Indian soldiers of the British East India Company rose against British control. | Resentment of British policies and disregard for religious customs | The British government took direct control of India | asia
the opening of the Suez Canal | 1869 | A waterway linked the Mediterranean and the Red Sea. | The wish for a shorter route between Europe and Asia | Britain occupied Egypt in 1882, partly to guard the new route | africa
the Berlin Conference | 1884 | European powers set rules for claiming African territory without any Africans present. | Competition among European states for African colonies | By 1914 almost all of Africa was under European rule | africa
the creation of the Congo Free State | 1885 | Leopold II of Belgium ruled a vast territory as his personal property and extracted rubber by force. | A king's wish for a colony of his own | Vast numbers of Congolese died under forced labor | africa
the Battle of Adwa | 1896 | Ethiopian forces defeated an invading Italian army. | Italy's attempt to conquer Ethiopia | Ethiopia remained independent | resistance
the Spanish-American War | 1898 | The United States defeated Spain and took overseas territories. | American sympathy for Cuban rebels and the sinking of the Maine | The United States acquired the Philippines, Guam and Puerto Rico | americas
the South African War | 1899 | Britain fought Dutch-descended settlers for control of lands rich in gold. | The discovery of gold in a republic governed by the Boers | The Boer republics became British colonies | africa
the spread of Social Darwinism | - | Writers misapplied the idea of natural selection to claim that some peoples were fit to rule others. | The misuse of Darwin's theory to explain differences among societies | Imperial conquest was presented as natural and justified | ideas
the growth of export economies | - | Colonies were made to specialize in raw materials such as cotton, rubber and palm oil. | Industrial demand for raw materials and for markets | Colonial economies became dependent on the export of a few products | ideas
""")

_topic("wh_responses", 6, "Resistance & Migration", "Colonized and pressured peoples resisted by force, by reform and "
       "through religious movements. Cheap transport and economic need set millions of people moving, and receiving "
       "societies often tried to shut them out.", """
the Irish Potato Famine | 1845 | A crop disease caused mass starvation and emigration. | Dependence on a single crop and British policies during the blight | Millions of Irish emigrated, many to the United States | migration
the Taiping Rebellion | 1850 | A vast uprising led by a man who claimed to be the brother of Jesus nearly toppled the Qing. | Poverty, population pressure and anger at Qing weakness | Some twenty million people died and the Qing were badly weakened | china
the Xhosa cattle-killing movement | 1856 | Following a prophecy, a southern African people destroyed their herds, expecting the British to be driven out. | Loss of land to British settlers and a prophetic vision | Famine weakened the Xhosa and eased British conquest | religious
the Battle of Isandlwana | 1879 | A Zulu army defeated a British force in southern Africa. | British invasion of the Zulu kingdom | Britain sent reinforcements and defeated the Zulu later that year | armed
the Chinese Exclusion Act | 1882 | The United States barred Chinese laborers from immigrating. | Hostility toward Chinese workers in the American West | Chinese immigration to the United States fell sharply | migration
the Ghost Dance movement | 1890 | Native Americans performed a ritual they believed would restore their lands and way of life. | The loss of land and the destruction of the bison herds | United States troops killed hundreds of Lakota at Wounded Knee | religious
the Boxer Rebellion | 1900 | A Chinese society attacked foreigners and Chinese Christians. | Resentment of foreign influence and missionaries in China | Foreign armies crushed the uprising and imposed heavy payments on China | china
the White Australia policy | 1901 | A new government restricted immigration by non-Europeans. | Racial prejudice and fear of competition from Asian workers | Asian immigration to Australia was largely blocked for decades | migration
the migration of indentured laborers | - | Workers from India and China signed contracts to labor on plantations and railways overseas. | Poverty at home and the demand for labor after the end of slavery | Indian and Chinese communities took root in the Caribbean, Africa and Southeast Asia | migration
the formation of ethnic enclaves | - | Migrants settled together in neighborhoods where they kept their language and customs. | Chain migration and discrimination in receiving societies | Migrant cultures were preserved in cities far from their homelands | migration
""")

_topic("wh_wwi", 7, "World War I & Its Aftermath", "Old empires collapsed in the first decades of the twentieth century. "
       "The First World War, fought with industrial weapons, redrew borders and left grievances that led to a second.", """
the Mexican Revolution | 1910 | Peasants, workers and reformers overthrew a long dictatorship. | Unequal land ownership and the long rule of Porfirio Díaz | A new constitution promised land reform and limited foreign ownership | revolutions
the fall of the Qing dynasty | 1911 | A revolution ended more than two thousand years of imperial rule in China. | Foreign domination and the failure of Qing reforms | China became a republic but soon fell into disorder | revolutions
the outbreak of World War I | 1914 | The assassination of an Austrian archduke drew the great powers into war. | Militarism, alliances, imperial rivalry and nationalism | Millions died in a war of trenches and industrial weapons | war
the Armenian genocide | 1915 | The Ottoman government deported Armenians and killed about a million of them. | Wartime suspicion of a Christian minority and extreme nationalism | Armenian life in eastern Anatolia was all but wiped out | war
the Russian Revolution | 1917 | The Bolsheviks seized power and set up the first communist state. | Military defeats, food shortages and the weakness of the tsar's government | Russia left the war and became the Soviet Union | revolutions
the Treaty of Versailles | 1919 | The peace settlement blamed Germany for the war and imposed reparations. | The Allied victory and French demands for security | German resentment helped extremists win support | peace
the creation of the mandate system | 1920 | Former Ottoman and German lands were placed under Britain, France and other Allies. | The defeat of the Ottoman Empire and German Empire | Arab hopes for independence were disappointed | peace
the founding of the Turkish Republic | 1923 | Atatürk created a secular nation-state from the core of the Ottoman Empire. | The collapse of the Ottoman Empire and a nationalist war of independence | Turkey adopted Western law, dress and the Latin alphabet | peace
the use of total war | - | Governments mobilized entire economies and populations for the war effort. | The demands of industrial warfare between great powers | Civilians became workers, targets and subjects of propaganda | war
the use of trench warfare | - | Armies dug in along fortified lines that machine guns and artillery made nearly impossible to break. | The power of machine guns and artillery against attacking troops | The western front was stalemated for years with huge casualties | war
""")

_topic("wh_wwii", 7, "Depression, Dictatorship & World War II", "Economic collapse discredited liberal governments and "
       "brought dictators to power. Their aggression led to a second, even more destructive, world war.", """
Mussolini's rise to power | 1922 | A fascist leader took control of Italy and built a one-party state. | Fear of communism and anger over Italy's gains from the war | Fascism became a model for other movements | dictators
the first Soviet Five-Year Plan | 1928 | Stalin's government forced rapid industrialization and collectivized agriculture. | Stalin's determination to catch up with the industrial powers | Industry grew, but millions died in famine | dictators
the Great Depression | 1929 | A stock market crash in the United States led to a worldwide economic collapse. | Overproduction, speculation and the fragile finances left by the war | Unemployment soared and world trade shrank | economy
the Japanese invasion of Manchuria | 1931 | Japan's army seized a resource-rich region of northeastern China. | Japan's need for raw materials and the army's ambitions | The League of Nations proved unable to stop aggression | aggression
Hitler's appointment as chancellor | 1933 | The Nazi leader took power in Germany and quickly ended democracy. | Economic crisis and resentment of the Versailles settlement | Germany rearmed and persecuted Jews | dictators
the Nanjing Massacre | 1937 | Japanese troops killed and assaulted vast numbers of Chinese civilians after capturing a city. | Japan's full-scale invasion of China | It remains a sore point between China and Japan | aggression
the German invasion of Poland | 1939 | Germany attacked its neighbor, and Britain and France declared war. | Hitler's expansionism and the failure of appeasement | The Second World War began in Europe | aggression
the dropping of atomic bombs on Japan | 1945 | The United States destroyed Hiroshima and Nagasaki with a new weapon. | The wish to end the war without an invasion of Japan | Japan announced its surrender within days | end
the founding of the United Nations | 1945 | The victorious powers created a new international organization to keep peace. | The failure of the League of Nations to prevent war | A lasting forum for international cooperation was established | end
the Holocaust | - | Nazi Germany murdered six million Jews and millions of others. | Nazi racial ideology and wartime control of Europe | The world resolved to define and punish genocide | end
""")

_topic("wh_coldwar", 8, "The Cold War", "After 1945 the United States and the Soviet Union competed for influence "
       "without fighting each other directly. Their rivalry shaped wars, alliances and revolutions around the world.", """
the Truman Doctrine | 1947 | The United States pledged to support countries resisting communism. | Fear of Soviet expansion into Greece and Turkey | Containment became the basis of American foreign policy | blocs
the founding of NATO | 1949 | The United States, Canada and western European countries formed a military alliance. | Soviet control of Eastern Europe and the blockade of Berlin | Europe was divided into rival military blocs | blocs
the Chinese Communist Revolution | 1949 | Mao Zedong's forces won a civil war and founded the People's Republic. | Peasant support for the Communists and the weakness of the Nationalist government | The world's most populous country became communist | communism
the Korean War | 1950 | Communist North Korea invaded the South, and the United States and China intervened. | The division of Korea into communist and non-communist states | Korea remained divided along nearly the same line | proxy
the Great Leap Forward | 1958 | Mao tried to industrialize China rapidly through communes and backyard furnaces. | Mao's wish to overtake the industrial powers quickly | Tens of millions died in famine | communism
the Cuban Revolution | 1959 | Fidel Castro overthrew a dictator and aligned Cuba with the Soviet Union. | Inequality and resentment of a dictatorship backed by the United States | A communist state was established close to the United States | communism
the building of the Berlin Wall | 1961 | East Germany sealed off the western part of the city. | The flight of East Germans to the West | The wall became the symbol of a divided Europe | blocs
the Cuban Missile Crisis | 1962 | The discovery of Soviet missiles in Cuba brought the superpowers close to nuclear war. | The Soviet decision to place nuclear missiles in Cuba | Both sides took steps to reduce the risk of nuclear war | proxy
the Soviet invasion of Afghanistan | 1979 | Soviet troops entered a neighboring country to prop up a communist government. | The weakness of Afghanistan's communist government | A long, costly war weakened the Soviet Union | proxy
the collapse of the Soviet Union | 1991 | The communist superpower broke apart into fifteen republics. | Economic stagnation, nationalist movements and Gorbachev's reforms | The Cold War ended | blocs
""")

_topic("wh_decolonization", 8, "Decolonization", "Between 1945 and 1975 most colonies in Asia and Africa became "
       "independent, some by negotiation and some by war. New states then had to build nations within borders drawn "
       "by others.", """
the independence and partition of India | 1947 | British India was divided into the separate states of India and Pakistan. | Decades of nationalist campaigning and religious divisions | Millions were displaced and hundreds of thousands killed | asia
the creation of Israel | 1948 | A Jewish state was declared in part of the British mandate of Palestine. | The Zionist movement, the Holocaust and the end of British rule | War followed and many Palestinians became refugees | middle_east
the Mau Mau uprising | 1952 | Kenyans fought British rule and the loss of their land to settlers. | The seizure of the best farmland by European settlers | Britain eventually granted Kenya independence | africa
the Battle of Dien Bien Phu | 1954 | Vietnamese forces defeated the French army. | Vietnamese nationalism under Ho Chi Minh | France withdrew and Vietnam was divided | asia
the Suez Crisis | 1956 | Egypt nationalized a canal and withstood an invasion by Britain, France and Israel. | Nasser's decision to nationalize the canal | The decline of British and French power became plain | middle_east
the independence of Ghana | 1957 | The first sub-Saharan African colony won freedom from Britain under Kwame Nkrumah. | A mass nationalist movement using strikes and boycotts | Independence movements across Africa were encouraged | africa
the independence of Algeria | 1962 | A long and brutal war ended French rule. | The refusal of France and its settlers to give up the colony | Some 900,000 European settlers left for France | africa
the Iranian Revolution | 1979 | A movement led by Ayatollah Khomeini overthrew the shah and founded an Islamic republic. | Opposition to the shah's dictatorship and Western influence | A government based on religious authority took power | middle_east
the end of apartheid | 1994 | South Africa held its first election open to all races and chose Nelson Mandela as president. | Internal resistance and international sanctions | White minority rule ended | africa
the Non-Aligned Movement | - | Newly independent states refused to join either Cold War bloc. | The wish of new nations to avoid domination by the superpowers | Both superpowers offered these states aid to win them over | asia
""")

_topic("wh_globalization", 9, "Globalization", "Since 1945, technology, trade and international institutions have tied "
       "the world's economies and cultures together more closely than ever, bringing new wealth and new problems.", """
the Universal Declaration of Human Rights | 1948 | The United Nations set out rights belonging to all people. | The atrocities of the Second World War | A common standard was created for judging how governments treat people | rights
the founding of OPEC | 1960 | Oil-exporting countries joined together to influence prices. | Producers' wish to control the price of their main export | Oil prices became a tool of economic and political pressure | economy
the economic reforms of Deng Xiaoping | 1978 | China opened to foreign investment and allowed private enterprise. | The failures of Mao's economic policies | China became the world's leading manufacturer | economy
the Tiananmen Square protests | 1989 | Chinese troops crushed a student movement for democracy. | Demands for political freedom to match economic reform | The Communist Party kept political control while continuing market reforms | rights
the launch of the World Wide Web | 1991 | A new system made the internet easy for the public to use. | Advances in computing and networking | Information and commerce moved online around the globe | technology
the creation of the European Union | 1993 | European countries formed a union with a common market and, later, a shared currency. | The wish to prevent war and to compete economically | Goods, money and people moved more freely among member states | economy
the Rwandan genocide | 1994 | Extremists killed more than half a million people, mostly Tutsi, in a hundred days. | Ethnic divisions hardened under colonial rule and a civil war | The international community was condemned for failing to act | rights
the founding of the World Trade Organization | 1995 | An international body was created to set and enforce the rules of trade. | The wish to lower barriers to trade | Tariffs fell further and trade among member states grew | economy
the Kyoto Protocol | 1997 | Industrialized countries agreed to limit their emissions of greenhouse gases. | Scientific evidence that human activity was warming the climate | Further climate talks led to the Paris Agreement of 2015 | environment
the Green Revolution | - | High-yield seeds, fertilizers and irrigation raised food production in developing countries. | Research aimed at preventing famine as populations grew | Harvests rose sharply, along with dependence on chemicals and water | environment
""")


# --------------------------------------------------------------------------- one passage per unit

_SRC = "A historian's interpretation, written for this practice set"


def _src(first_skill, body, easy, medium, hard):
    stim = passage(body, title=_SRC)
    pools = {"easy": [Item(*easy, stim)], "medium": [Item(*medium, stim)], "hard": [Item(*hard, stim)]}

    def wh_sources(rng, d):
        it = rng.choice(pools[d])
        return text(rng, it.prompt, it.right, list(it.wrong), sub="source_analysis", why=it.why, est=90,
                    tags=["world_history", "source_analysis"], stim=it.stim, qtype="passage_reading")
    wh_sources.pool_sizes = {d: 1 for d in pools}
    return first_skill, wh_sources


SOURCES = dict([
    _src("wh_tapestry",
         "The states of the thirteenth and fourteenth centuries did not invent their methods of rule. Song and Ming "
         "emperors relied on an examination system centuries old. Rulers from Mali to Delhi drew authority from "
         "Islam, which also gave them literate officials and a law that merchants trusted. What was new was the "
         "scale on which these inherited tools were used.",
         ("According to the passage, how did rulers of this period govern?", "By extending older traditions over larger territories",
          [("By abandoning religion as a basis for authority", "The passage says rulers drew authority from Islam."),
           ("By inventing entirely new systems of rule", "The passage says they did not invent their methods."),
           ("By copying European feudalism", "The passage does not mention it.")],
          "The author says the tools were inherited; the scale was new."),
         ("Which is an example of the 'examination system' the passage mentions?", "Tests on the Confucian classics used to choose Chinese officials",
          [("The mit'a labor tax of the Inca", "That was a labor obligation in the Andes."),
           ("The tribute collected by the Aztec", "That was a system of payments by conquered peoples."),
           ("The oaths sworn by European vassals", "That bound lords and vassals.")],
          "China's civil service examinations tested knowledge of Confucian texts."),
         ("Which evidence best supports the author's claim about the role of Islam in government?", "Mali's rulers employed Muslim scholars and made Timbuktu a center of learning",
          [("The Inca built roads through the Andes", "The Inca were not Muslim."),
           ("The Song printed paper money", "That concerns China's economy."),
           ("European lords granted land to knights", "That concerns feudal Europe.")],
          "Muslim scholars served as officials and judges in West African states.")),
    _src("wh_exchange",
         "Historians once described the Mongols only as destroyers. More recent work stresses what followed the "
         "conquests: for a century a traveler could cross Eurasia under a single authority that protected merchants, "
         "ran relay stations and moved skilled people from one end of the continent to the other. The same roads "
         "that carried silk and paper also carried plague.",
         ("What is the main argument of the passage?", "Mongol rule increased contact across Eurasia, with both good and bad results",
          [("The Mongols destroyed all trade in Eurasia", "The author says trade was protected."),
           ("The Mongols avoided contact with other peoples", "The passage describes intense contact."),
           ("The plague ended Mongol rule everywhere at once", "The passage does not claim that.")],
          "The author stresses exchange under Mongol protection and notes that disease spread too."),
         ("Which traveler's journey best illustrates the conditions described in the passage?", "Marco Polo",
          [("Christopher Columbus", "He sailed the Atlantic two centuries later."), ("Zheng He", "He traveled by sea after Mongol rule in China had ended."),
           ("Vasco da Gama", "He sailed around Africa in 1498.")],
          "Polo crossed Asia overland to the Mongol court."),
         ("The last sentence of the passage refers most directly to which development?", "The spread of the Black Death",
          [("The Columbian Exchange", "That involved the Americas after 1492."), ("The spread of smallpox to the Inca", "That happened in the sixteenth century."),
           ("The fall of Constantinople", "That was a military conquest.")],
          "Plague traveled along the trade routes in the fourteenth century.")),
    _src("wh_empires",
         "Gunpowder did not by itself create the great empires of early modern Asia. Cannon were expensive, and only "
         "rulers who could tax large populations could afford them. The Ottomans, Safavids and Mughals succeeded "
         "because they joined the new weapons to efficient ways of raising revenue and to officials who owed their "
         "careers to the ruler alone.",
         ("According to the passage, what did rulers need in addition to gunpowder weapons?", "Reliable revenue and loyal officials",
          [("Colonies across the ocean", "The passage is about land empires."), ("The support of the pope", "These were Muslim empires."),
           ("A large navy", "The passage does not mention navies.")],
          "The author says weapons had to be joined to taxation and dependent officials."),
         ("Which practice is an example of officials 'who owed their careers to the ruler alone'?", "The Ottoman devshirme",
          [("The European feudal contract", "Vassals had their own hereditary lands."), ("The Indian caste system", "That was a social hierarchy, not a system of recruitment."),
           ("The election of the Holy Roman Emperor", "That involved independent princes.")],
          "Boys taken through the devshirme were raised to serve the sultan."),
         ("Which evidence would best support the author's argument about revenue?", "The Mughals used zamindars to collect taxes on farmland across India",
          [("The Mughals built the Taj Mahal", "That shows how wealth was displayed."), ("The Safavids were Shia Muslims", "That concerns religion."),
           ("The Ottomans captured Constantinople", "That shows the weapons, not the revenue.")],
          "Efficient tax collection paid for armies and artillery.")),
    _src("wh_exploration",
         "The most important cargo to cross the Atlantic after 1492 was neither gold nor silver. Maize and potatoes "
         "from the Americas fed growing populations in Europe, Africa and China. Wheat, horses and cattle remade "
         "American landscapes. And germs to which the peoples of the Americas had no resistance killed on a scale "
         "that made conquest possible.",
         ("What is the passage mainly about?", "The biological exchange between the hemispheres",
          [("The profits of the silver trade", "The author says silver was not the most important cargo."),
           ("The navigation methods of the Portuguese", "They are not discussed."), ("The religious aims of the missionaries", "They are not mentioned.")],
          "The passage describes the movement of crops, animals and diseases."),
         ("The exchange described in the passage is known as", "The Columbian Exchange",
          [("The Middle Passage", "That was the voyage of enslaved Africans to the Americas."), ("The Manila galleon trade", "That carried silver across the Pacific."),
           ("The triangular trade", "That term describes Atlantic commerce in goods and people.")],
          "Historians use this name for the transfer of plants, animals and microbes after 1492."),
         ("Which evidence best supports the claim in the passage's last sentence?", "Smallpox struck Tenochtitlan while Cortés was besieging it",
          [("Spain and Portugal signed the Treaty of Tordesillas", "That divided claims between two European powers."),
           ("The caravel used triangular sails", "That concerns ship design."), ("Potosí produced huge amounts of silver", "That concerns mining.")],
          "Epidemics devastated Native societies and weakened their resistance.")),
    _src("wh_revolutions",
         "The revolutions of the Atlantic world spoke a common language of rights, but they did not mean the same "
         "thing by it. In North America the leaders were property owners who kept slavery. In France the revolution "
         "turned against the nobility and the Church. Only in Haiti did those at the bottom of society, the "
         "enslaved, seize the promise of liberty for themselves.",
         ("What point does the author make about the Atlantic revolutions?", "They shared ideas but differed in who benefited",
          [("They had nothing in common", "The author says they shared a language of rights."), ("They all abolished slavery at once", "The author says North America kept slavery."),
           ("They were all led by enslaved people", "Only Haiti's was.")],
          "The passage contrasts three revolutions that used the same vocabulary."),
         ("The 'common language of rights' came most directly from", "The Enlightenment",
          [("The Protestant Reformation", "That was a religious movement of the sixteenth century."), ("Mercantilism", "That was an economic policy."),
           ("The divine right of kings", "The revolutions rejected it.")],
          "Enlightenment thinkers wrote of natural rights and government by consent."),
         ("Which later development best fits the pattern the author describes for Haiti?", "The uprising of enslaved workers in Jamaica in 1831",
          [("The unification of Germany", "That was a nationalist project led by Prussia."), ("The Tanzimat reforms", "Those were Ottoman reforms from above."),
           ("The Meiji Restoration", "That was led by Japanese elites.")],
          "As in Haiti, the enslaved themselves rose to claim their freedom.")),
    _src("wh_imperialism",
         "Nineteenth-century empires were built with new tools. Steamships carried troops upriver, quinine protected "
         "them from malaria, and the machine gun made small forces overwhelming. But technology explains only how "
         "Europeans conquered, not why. For that, one must look to factories hungry for rubber and cotton, to "
         "rivalry among states, and to the conviction that conquest was a civilizing duty.",
         ("According to the passage, what does technology explain?", "How Europeans were able to conquer",
          [("Why Europeans wanted colonies", "The author says technology does not explain why."), ("Why colonized peoples welcomed empire", "The passage does not say that."),
           ("How colonies became independent", "That is not discussed.")],
          "The author separates the means of conquest from its motives."),
         ("Which event best illustrates the 'rivalry among states' the passage mentions?", "The Berlin Conference",
          [("The Taiping Rebellion", "That was an uprising within China."), ("The Irish Potato Famine", "That was a subsistence crisis."),
           ("The Meiji Restoration", "That was a change of government in Japan.")],
          "European powers met to divide Africa among themselves."),
         ("Which speaker of the late 1800s best shares the 'conviction' described in the last sentence?", "A minister who says that his country has a duty to bring law and schools to 'backward' peoples",
          [("A merchant who says that a colony should buy only from the country that rules it", "That is mercantilism, an argument about profit and not about duty."),
           ("A socialist who says that empires exist to find new markets for the owners of factories", "That explains empire by greed and attacks it."),
           ("A writer who says that strong nations are bound to destroy weak ones, as in nature", "That is Social Darwinism. It speaks of a struggle, not of a duty to the conquered.")],
          "Those who spoke of a civilizing mission presented conquest as a service to the conquered. The passage calls it a “duty,” which sets it apart from claims about profit or the survival of the fittest.")),
    _src("wh_wwi",
         "The peace of 1919 was meant to end a war and prevent another. It did the first but not the second. The "
         "victors redrew borders in the name of self-determination, yet applied the principle only in Europe. "
         "Germans judged the terms a humiliation, and peoples in Asia and Africa who had hoped for freedom found "
         "one set of rulers exchanged for another.",
         ("What is the author's judgment of the peace of 1919?", "It ended the war but created new grievances",
          [("It created a lasting peace", "The author says it did not prevent another war."), ("It gave independence to all colonies", "The author says the principle applied only in Europe."),
           ("It was welcomed in Germany", "Germans considered it a humiliation.")],
          "The passage lists the resentments the settlement produced."),
         ("Which arrangement is an example of 'one set of rulers exchanged for another'?", "The mandate system",
          [("The Truman Doctrine", "That came after the Second World War."), ("The Berlin Conference", "That was held in 1884."),
           ("The Tanzimat reforms", "Those were Ottoman reforms of the nineteenth century.")],
          "Former Ottoman lands passed to British and French control."),
         ("Which development best supports the author's claim about Germany?", "Hitler's rise to power on promises to overturn the treaty",
          [("The founding of the Turkish Republic", "That concerns the former Ottoman lands."), ("The Russian Revolution", "That took place before the treaty."),
           ("The Mexican Revolution", "That was unrelated to the treaty.")],
          "Resentment of the settlement helped extremists win support.")),
    _src("wh_coldwar",
         "The Cold War stayed cold only where it began. Europe, divided and heavily armed, stayed at "
         "peace. The killing happened elsewhere, in Korea, Vietnam, Angola and Afghanistan, where local conflicts "
         "over land and power were fed with weapons and money by two distant patrons. For most of the world the "
         "Cold War was not cold.",
         ("What is the author's main point?", "The Cold War's violence was concentrated outside Europe",
          [("The Cold War involved no fighting", "The author says it was not cold for most of the world."), ("Europe suffered the most deaths", "The author says Europe stayed at peace."),
           ("The superpowers fought each other directly", "They acted through others.")],
          "The passage contrasts a peaceful Europe with wars elsewhere."),
         ("The conflicts described in the passage are best called", "Proxy wars",
          [("Wars of religion", "They were fed by superpower rivalry."), ("Total wars between great powers", "The superpowers did not fight each other directly."),
           ("Colonial conquests", "They were conflicts within and between newer states.")],
          "Each superpower backed a side instead of fighting directly."),
         ("Which group of states tried to avoid the pattern the author describes?", "The Non-Aligned Movement",
          [("NATO", "That was the Western military alliance."), ("The Warsaw Pact", "That was the Soviet alliance."),
           ("The European Union", "That was an economic and political union.")],
          "Its members refused to join either bloc.")),
    _src("wh_globalization",
         "Globalization is often described as if it were a force of nature. It was built by decisions: to lower "
         "tariffs, to let capital cross borders, to put goods in standard steel boxes that any port could handle. "
         "Those decisions lifted hundreds of millions out of poverty in Asia. They also moved factories away from "
         "old industrial regions and tied every economy to crises that begin somewhere else.",
         ("How does the author characterize globalization?", "As the result of choices, with both gains and costs",
          [("As an unstoppable natural process", "The author rejects that description."), ("As harmful to every country", "The author notes large gains in Asia."),
           ("As a process that ended in 1945", "The passage describes recent decades.")],
          "The author says it was built by decisions and lists benefits and harms."),
         ("Which organization is most closely tied to the decision 'to lower tariffs'?", "The World Trade Organization",
          [("OPEC", "That coordinates oil exporters."), ("The Non-Aligned Movement", "That was a Cold War grouping."),
           ("The League of Nations", "That was an interwar peace organization.")],
          "The WTO sets and enforces the rules of international trade."),
         ("Which development best illustrates the gains the author describes in Asia?", "China's growth after the economic reforms of Deng Xiaoping",
          [("The Great Leap Forward", "That caused famine."), ("The Tiananmen Square protests", "Those concerned political freedom."),
           ("The partition of India", "That was a political division in 1947.")],
          "Opening to trade and investment made China the leading manufacturer.")),
])

# A second set: one passage for the second topic of each unit that has two.
SOURCES.update(dict([
    _src("wh_belief",
         "Rulers of the sixteenth and seventeenth centuries rarely treated religion as a private matter. A shared "
         "faith was a claim to legitimacy, and a rival faith inside the borders looked like a rival loyalty. The "
         "Safavid shahs imposed Shia Islam partly to mark their subjects off from the Sunni Ottomans next door; "
         "German princes chose Lutheranism or Catholicism for their territories and expected their subjects to "
         "follow. Akbar's tolerance in Mughal India was the exception, and it too was a strategy: an emperor ruling "
         "a Hindu majority could not afford to govern as the head of one community.",
         ("What is the main argument of the passage?", "Rulers of the period used religion as a tool for strengthening their rule",
          [("Rulers of the period kept religion out of government", "The passage says they rarely treated it as private."),
           ("Religious tolerance was the normal policy of the period", "Akbar's tolerance is called the exception."),
           ("The Ottomans and Safavids shared a single faith", "The passage contrasts Sunni Ottomans with Shia Safavids.")],
          "Faith is described as a claim to legitimacy, and even tolerance is called a strategy."),
         ("The choices of the German princes described in the passage followed which development?", "The Protestant Reformation",
          [("The Council of Trent", "That was the Catholic Church's response, not the cause of the division."),
           ("The Battle of Chaldiran", "That was fought between the Ottomans and the Safavids."),
           ("The rise of Sikhism", "That took place in the Punjab.")],
          "Luther's challenge split Western Christianity and left princes to choose a church for their lands."),
         ("Which evidence best supports the author's claim about Akbar?", "He ended the tax on non-Muslims and appointed Hindus to high office",
          [("He built the Taj Mahal as a tomb for his wife", "That was Shah Jahan, and it does not concern policy toward Hindus."),
           ("He defeated the Safavids with firearms at Chaldiran", "That was an Ottoman victory."),
           ("He required his subjects to convert to Islam", "That would contradict the tolerance the passage describes.")],
          "Removing the tax and sharing office were practical ways to govern a Hindu majority.")),
    _src("wh_colonial",
         "Sugar made the Atlantic slave trade what it became. Cane had to be cut and crushed within hours, in "
         "tropical heat, on a schedule no free worker would accept, and planters in Brazil and the Caribbean found "
         "that it paid to work enslaved people to death and buy more. Of the roughly twelve million Africans carried "
         "across the ocean, the large majority went to sugar colonies, not to North America. The profits financed "
         "ships, insurers and banks in Europe, which is why arguments about ending the trade, when they came, were "
         "arguments about the whole Atlantic economy and not only about cruelty.",
         ("According to the passage, why did the Atlantic slave trade grow so large?", "Sugar planting depended on a constant supply of forced labor",
          [("European states wanted to settle Africa", "The passage is about labor for American plantations."),
           ("Free workers competed for plantation jobs", "The passage says no free worker would accept the schedule."),
           ("North America received most enslaved Africans", "The passage says the large majority went to sugar colonies.")],
          "The author ties the scale of the trade to the labor demands of sugar."),
         ("The policy under which European states promoted such colonies to enrich themselves is called", "mercantilism",
          [("the casta system", "That ranked people in Spanish colonies by ancestry."),
           ("the encomienda system", "That granted Spanish settlers the labor of Native communities."),
           ("feudalism", "That bound lords and vassals in medieval Europe.")],
          "Mercantilist governments sought wealth through colonies and controlled trade."),
         ("Which evidence would best support the author's claim about where enslaved Africans were taken?",
          "Shipping records showing that Brazil and the Caribbean received most of those carried across the Atlantic",
          [("Accounts of Maroon communities formed in remote areas", "Those show resistance, not destinations."),
           ("Ledgers of the Dutch East India Company's trade in Asian spices", "Those concern a different ocean and trade."),
           ("Reports of silver output from the mines at Potosí", "Those concern Spanish mining in the Andes.")],
          "Destination records are direct evidence for a claim about destinations.")),
    _src("wh_industrial",
         "Britain industrialized first, and for a long time historians explained this by British inventiveness. The "
         "explanation runs into trouble when one notices that China had coal, skilled artisans and busy markets as "
         "well. A more convincing account looks at prices. British wages were high and British coal was cheap and "
         "close to the surface, so a machine that replaced workers by burning fuel paid for itself there and almost "
         "nowhere else. Once the machines existed and improved, they made sense in other countries too, which is how "
         "governments in Japan, Egypt and Russia came to import a revolution that began as a response to local costs.",
         ("What is the main argument of the passage?", "Industrialization began in Britain because machines were unusually profitable there",
          [("Britain industrialized because its people were more inventive", "The author calls that explanation troubled."),
           ("China lacked the coal needed to industrialize", "The passage says China had coal."),
           ("Industrialization never spread beyond Britain", "The last sentence describes its spread.")],
          "High wages and cheap coal made labor-saving machines pay in Britain."),
         ("Which is an example of a government importing industrialization, as the last sentence describes?", "The Meiji Restoration",
          [("The publication of The Communist Manifesto", "That was a call to workers, not a government program."),
           ("The growth of labor unions", "Unions were organized by workers."),
           ("The Taiping Rebellion", "That was an uprising against the Qing dynasty.")],
          "Japan's new government deliberately built railways, factories and shipyards on Western models."),
         ("Which evidence best supports the author's explanation?", "Early steam engines spread fastest in the British districts where coal was cheapest",
          [("Britain produced many talented inventors", "That supports the explanation the author questions."),
           ("China printed paper money centuries earlier", "That does not bear on wages or fuel costs."),
           ("British factory workers later formed unions", "That is a result of industrialization, not a cause.")],
          "If cost drove adoption, machines should appear first where fuel was cheapest.")),
    _src("wh_responses",
         "The millions who left India and China in the nineteenth century are often left out of the story of global "
         "migration, which tends to be told as a European one. They went to cut sugar in Mauritius, Fiji and the "
         "Caribbean, to lay track in the American West and East Africa, to mine tin in Malaya. Most signed contracts "
         "of indenture, a few years of labor for passage and a wage, and many never earned the passage home. Where "
         "they settled, they built temples, shops and newspapers of their own. Governments in the places they "
         "arrived answered with laws, of which the Chinese Exclusion Act and the White Australia policy are only the "
         "best known.",
         ("What is the main point of the passage?", "Asian laborers were a large part of nineteenth-century migration and met legal barriers",
          [("Only Europeans migrated in large numbers in this period", "The author says that version leaves people out."),
           ("Indentured workers usually returned home wealthy", "The passage says many never earned the passage home."),
           ("Receiving governments welcomed Asian migrants", "The passage ends with laws passed against them.")],
          "The author restores Indian and Chinese migrants to the story and notes the response to them."),
         ("The neighborhoods with 'temples, shops and newspapers of their own' are examples of", "ethnic enclaves",
          [("Maroon communities", "Those were settlements of people who had escaped slavery."),
           ("spheres of influence", "Those were zones of foreign commercial privilege, as in China."),
           ("settler colonies", "Those were territories taken over by colonists from an imperial power.")],
          "Migrants who settle together and keep their institutions form ethnic enclaves."),
         ("Which evidence best supports the claim that governments 'answered with laws'?", "The United States barred Chinese laborers from immigrating in 1882",
          [("Indian workers signed contracts of indenture", "That describes the terms of migration."),
           ("Chinese workers helped build railroads", "That describes the migrants' work."),
           ("Migrants sent money home to their families", "That concerns the migrants, not the governments.")],
          "An exclusion law is a direct example of a legal response.")),
    _src("wh_wwii",
         "The dictatorships of the 1930s are sometimes described as a return to older tyranny. They were closer to "
         "the opposite. Fascist Italy, Nazi Germany and the Soviet Union under Stalin all depended on tools that had "
         "barely existed a generation before: radio and film that reached every village, a single mass party, "
         "schools and youth leagues run by the state, and police who kept files on ordinary people. An "
         "eighteenth-century king wanted obedience and taxes. These governments wanted enthusiasm, and they had the "
         "means to demand it, which is the sense of the word totalitarian.",
         ("What is the main claim of the passage?", "The dictatorships of the 1930s used modern methods to control whole societies",
          [("The dictatorships of the 1930s copied eighteenth-century kings", "The author says they were closer to the opposite."),
           ("The dictatorships of the 1930s avoided mass media", "Radio and film are named as their tools."),
           ("The dictatorships of the 1930s asked only for taxes", "That is what the author says kings wanted.")],
          "New tools let these states demand participation, not just obedience."),
         ("Which was an example of one of these governments directing its whole economy?", "The Soviet Five-Year Plans",
          [("The Treaty of Versailles", "That was the peace settlement of 1919."),
           ("The mandate system", "That placed former Ottoman and German lands under British and French control."),
           ("The Marshall Plan", "That was postwar American aid to Western Europe.")],
          "Stalin's plans set production targets for the entire Soviet economy."),
         ("Which evidence best supports the author's contrast between these governments and earlier monarchies?",
          "Mass rallies and youth organizations that citizens were expected to join",
          [("Kings who claimed to rule by divine right", "That describes the earlier monarchies only."),
           ("Armies paid for by taxes on peasants", "Both kinds of state taxed and kept armies."),
           ("Borders fixed by treaties among great powers", "That does not distinguish the two kinds of rule.")],
          "Required participation shows a demand for enthusiasm, which is the author's distinction.")),
    _src("wh_decolonization",
         "Independence came to most of Asia and Africa within about twenty years of 1945, and it is tempting to "
         "treat that as one event. The routes differed a great deal. Britain left India after negotiation, though "
         "the partition that accompanied its departure killed hundreds of thousands. Ghana's independence was won "
         "largely by strikes, boycotts and elections. Where a colony held many European settlers, as Algeria and "
         "Kenya did, the colonial power fought, and the wars were long and brutal. What the new states shared "
         "afterward was a problem: borders drawn by empires, enclosing peoples who had not chosen one another.",
         ("What is the main argument of the passage?", "Colonies reached independence by different paths but faced a common problem afterward",
          [("Every colony won independence through a long war", "India and Ghana are given as other paths."),
           ("Decolonization was complete before 1945", "The passage dates it to the twenty years after 1945."),
           ("The new states redrew their borders to match their peoples", "The passage says they inherited imperial borders.")],
          "The author stresses varied routes and a shared inheritance of colonial borders."),
         ("The leader most closely associated with the path the passage describes for Ghana was", "Kwame Nkrumah",
          [("Ho Chi Minh", "He led the Vietnamese struggle against France."),
           ("Jomo Kenyatta", "He was the leader of independent Kenya."),
           ("Gamal Abdel Nasser", "He was the leader of Egypt during the Suez Crisis.")],
          "Nkrumah organized the strikes and won the elections that led to independence in 1957."),
         ("Which evidence best supports the author's claim about colonies with many European settlers?",
          "France fought for eight years before leaving Algeria",
          [("India and Pakistan became independent in 1947", "India is the passage's example of negotiation."),
           ("Ghana became independent under an elected government", "Ghana is the example of a largely peaceful path."),
           ("Many new states joined the Non-Aligned Movement", "That concerns foreign policy after independence.")],
          "Algeria had a large settler population, and France fought from 1954 to 1962 to keep it.")),
]))

FAMILIES = {}
for _skill in TOPICS:
    _fns = _make(_skill) + ([SOURCES[_skill]] if _skill in SOURCES else [])
    FAMILIES[_skill] = {d: list(_fns) for d in ("easy", "medium", "hard")}

_UNIT_NAMES = {1: "The Global Tapestry, 1200–1450", 2: "Networks of Exchange, 1200–1450", 3: "Land-Based Empires, 1450–1750",
               4: "Transoceanic Interconnections, 1450–1750", 5: "Revolutions, 1750–1900",
               6: "Consequences of Industrialization, 1750–1900", 7: "Global Conflict, 1900–present",
               8: "Cold War & Decolonization", 9: "Globalization"}
UNITS = [(f"wh_u{u}", f"Unit {u} · {name}", [s for s, (su, _, _) in TOPICS.items() if su == u])
         for u, name in _UNIT_NAMES.items()]
