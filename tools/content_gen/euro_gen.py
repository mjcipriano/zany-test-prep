"""Question families for AP European History.

Built like world_gen: each topic is a table of developments

    name | year | what it was | what led to it | what followed | group

from which identification, cause, effect and chronology questions are made.
Each unit also has one short secondary-source passage written for this app.
Wrong answers for descriptions, causes and effects are written per development
in wrong_euro.
"""
from __future__ import annotations

from .ap_core import Item, passage, text
from .notes_euro import NOTES, note  # noqa: F401  (NOTES is read by review_units)
from .teaching_ap import card
from .wrong_euro import WRONG

TOPICS = {}     # skill id -> (unit number, title, [entries])
CARDS = {}
TITLES = {}


def _cap(s):
    return s[0].upper() + s[1:]


# Developments that lasted longer than the one year their row carries, as (first year, last year). A chronology
# question never sets two developments against each other when these spans touch or overlap, because "earliest"
# or "latest" would then have two defensible answers (the Council of Trent opened before the Peace of Augsburg
# and closed after it). A row not listed here counts as its single year.
_SPAN = {
    "the invention of the printing press": (1440, 1455),
    "the voyage of Columbus": (1492, 1493),
    "the voyage of Vasco da Gama": (1497, 1499),
    "the German Peasants' War": (1524, 1525),
    "the founding of the Jesuits": (1534, 1540),
    "the Council of Trent": (1545, 1563),
    "the English Civil War": (1642, 1651),
    "the personal rule of Louis XIV": (1661, 1715),
    "the Glorious Revolution": (1688, 1689),
    "the Peace of Utrecht": (1713, 1715),
    "the publication of Locke's Two Treatises of Government": (1689, 1690),
    "the publication of the Encyclopédie": (1751, 1772),
    "the Seven Years' War": (1756, 1763),
    "the Haitian Revolution": (1791, 1804),
    "the Reign of Terror": (1793, 1794),
    "the Congress of Vienna": (1814, 1815),
    "the improvement of the steam engine by James Watt": (1765, 1776),
    "the Crimean War": (1853, 1856),
    "the unification of Italy": (1859, 1870),
    "the Berlin Conference": (1884, 1885),
    "the Dreyfus Affair": (1894, 1906),
    "the founding of the League of Nations": (1919, 1920),
    "the German hyperinflation": (1922, 1923),
    "the Great Depression": (1929, 1939),
    "the Spanish Civil War": (1936, 1939),
    "the Battle of Stalingrad": (1942, 1943),
    "the Marshall Plan": (1947, 1952),
    "the Treaty of Rome": (1957, 1958),
    "the rise of Solidarity": (1980, 1981),
    "the Maastricht Treaty": (1992, 1993),
    "the Thirty Years' War": (1618, 1648),
    "the partitions of Poland": (1772, 1795),
    "the Continental System": (1806, 1814),
    "the Chartist movement": (1838, 1848),
    "the New Economic Policy": (1921, 1928),
}


def _overlap(picks):
    """True when any two of the picked developments share a year of their real spans."""
    spans = sorted(_SPAN.get(e[0], (e[1], e[1])) for e in picks)
    last = spans[0][1]
    for start, end in spans[1:]:
        if start <= last:
            return True
        last = max(last, end)
    return False


def _topic(skill, unit, title, intro, block):
    rows = []
    for line in block.strip().splitlines():
        p = [x.strip() for x in line.split("|")]
        assert len(p) == 6 and all(p), line
        rows.append((p[0], int(p[1]) if p[1] != "-" else None, p[2], p[3], p[4], p[5]))
    assert len(rows) >= 8, skill
    TOPICS[skill] = (unit, title, rows)
    TITLES[skill] = title
    brief = lambda e: f"{_cap(e[0])}{_when(e)}: {e[2]}"
    first = rows[0]
    CARDS[skill] = card(title, intro, [brief(e) for e in rows[:4]],
                        f"Cause and effect: {first[3].rstrip('.')} → {first[0]} → {first[4].rstrip('.')}.",
                        ("More developments to know", "Place each in time and connect it to what came before and after.",
                         [brief(e) for e in rows[4:8]]))


def _when(e):
    """The year in brackets, unless the name already gives it ("the revolutions of 1848")."""
    return f" ({e[1]})" if e[1] and str(e[1]) not in e[0] else ""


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
    return f"{_cap(e[0])} came in {e[1]}, {n} year{'s' if n != 1 else ''} {'later' if first else 'earlier'} than {right[0]}."


def _misplaced(order):
    """The first pair of neighbors that a wrong sequence has the wrong way round."""
    a, b = next((a, b) for a, b in zip(order, order[1:]) if a[1] > b[1])
    return f"{_cap(b[0])} ({b[1]}) came before {a[0]} ({a[1]})."


def _make(skill):
    unit, title, entries = TOPICS[skill]
    dated = [e for e in entries if e[1] and not any(ch.isdigit() for ch in e[0])]
    tags = ["european_history", f"unit_{unit}"]

    def eu_identify(rng, d):
        e = rng.choice(entries)
        if d == "hard" or (d == "medium" and rng.random() < 0.5):
            return text(rng, f"Which statement best describes {e[0]}?", e[2].rstrip("."), _wrong(rng, e, "d"),
                        sub="identification", tags=tags + ["identification"], why=f"{_cap(e[0])}{_when(e)}: {e[2]}")
        wrong = _names(rng, skill, e, near=(d != "easy"))
        return text(rng, f"{e[2]} Which development does this describe?", _cap(e[0]),
                    [(_cap(w), _about(w)) for w in wrong],
                    sub="identification", tags=tags + ["identification"], why=f"The description fits {e[0]}{_when(e)}.")

    def eu_effect(rng, d):
        e = rng.choice(entries)
        return text(rng, f"Which of the following was a direct result of {e[0]}?", e[4], _wrong(rng, e, "e"),
                    sub="causation", tags=tags + ["effects"], why=f"{_cap(e[0])}{_when(e)}: {e[2]} What followed: {e[4]}.")

    def eu_cause(rng, d):
        e = rng.choice(entries)
        return text(rng, f"Which of the following most directly contributed to {e[0]}?", e[3], _wrong(rng, e, "c"),
                    sub="causation", tags=tags + ["causes"], why=f"{_cap(e[0])}{_when(e)}: {e[2]} What lay behind it: {e[3]}.")

    def eu_chronology(rng, d):
        # Easy asks for the earliest of four developments, and the answer stands
        # clear of the rest. Medium asks for the earliest or the latest and the
        # answer has a close rival. Hard asks for the whole order.
        first = d == "easy" or (d == "medium" and rng.random() < 0.5)
        found = []
        for _ in range(300):
            picks = rng.sample(dated, 3 if d == "hard" else 4)
            years = sorted(e[1] for e in picks)
            if _overlap(picks):        # equal years, or real dates that run into each other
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

    for fn in (eu_identify, eu_effect, eu_cause, eu_chronology):
        fn.__doc__ = f"{fn.__name__} for {title}"
    return [eu_identify, eu_effect, eu_cause, eu_chronology]


# --------------------------------------------------------------------------- the developments

_topic("eu_renaissance", 1, "Renaissance & Exploration", "From about 1450 Europeans recovered the learning of Greece "
       "and Rome, printed it, and sailed beyond the waters they knew. Stronger monarchies paid for the voyages and "
       "took the profits.", """
the invention of the printing press | 1450 | Johannes Gutenberg's press with movable metal type made books far cheaper and quicker to produce. | Growing demand for books among scholars, clergy and merchants, and advances in metalworking | Ideas spread faster than church or state could control them | culture
the fall of Constantinople | 1453 | Ottoman forces captured the Byzantine capital and ended the Byzantine Empire. | The long decline of Byzantine power and the Ottomans' use of heavy cannon | Greek scholars and manuscripts moved west in greater numbers, and the Ottomans became the leading power of southeastern Europe | politics
the voyage of Columbus | 1492 | A Genoese captain sailing for Spain crossed the Atlantic and reached the Caribbean. | Spain's wish for a westward sea route to the spice trade of Asia | Lasting contact began between Europe and the Americas | exploration
the Treaty of Tordesillas | 1494 | Spain and Portugal divided the lands they were exploring outside Europe along a line in the Atlantic. | Rival Spanish and Portuguese claims after Columbus's first voyage | Portugal claimed Brazil, and Spain claimed most of the rest of the Americas | exploration
the voyage of Vasco da Gama | 1498 | A Portuguese fleet reached India by sailing around the southern tip of Africa. | Portugal's decades of exploration down the African coast in search of a sea route to Asia | Portugal built an empire of trading posts around the Indian Ocean | exploration
the publication of The Prince | 1532 | Machiavelli's treatise advised rulers to judge political actions by their results, not by Christian morality. | The instability of the Italian city-states, invaded repeatedly by France and Spain | Political thought began to treat the state as a secular subject of study | culture
the rise of Italian humanism | - | Scholars revived the study of classical Greek and Roman texts and stressed human achievement and civic life. | The wealth of the Italian city-states and the recovery of ancient manuscripts | Education shifted toward history, rhetoric and moral philosophy, and art celebrated the individual | culture
the Columbian Exchange | - | Plants, animals, people and diseases moved between the Eastern and Western Hemispheres. | Regular Atlantic crossings after the voyages of the 1490s | American crops such as the potato fed a growing European population, while disease devastated Native Americans | exploration
the rise of the new monarchies | - | Rulers in France, England and Spain strengthened royal power through new taxes, control of armed force and justice, and officials loyal to the crown. | The weakening of the nobility in long wars and the growth of royal revenue | More centralized states emerged in western Europe | politics
the Northern Renaissance | - | Humanist learning spread north of the Alps, where scholars such as Erasmus applied it to the Bible and to the reform of religion. | The printing press and trade between Italy and the towns of the Low Countries and Germany | Calls for the reform of the church grew among educated Christians before Luther | culture
the Atlantic slave trade | - | European ships carried some twelve million enslaved Africans across the Atlantic to work in the Americas. | The demand for labor on sugar and other plantations after disease and overwork had killed Indigenous workers | A plantation economy grew up around the Atlantic and enriched European merchants | economy
""")

_topic("eu_reformation", 2, "The Age of Reformation", "In 1517 a dispute over indulgences began the breakup of Western "
       "Christianity. Princes chose sides, the Catholic Church reformed itself, and a century of religious war ended "
       "only when states agreed to stop fighting over faith.", """
the posting of the Ninety-five Theses | 1517 | Martin Luther publicly challenged the sale of indulgences and the authority behind it. | Anger at the sale of indulgences to pay for the rebuilding of St. Peter's in Rome | A movement began that split Western Christianity | protestant
the Diet of Worms | 1521 | Luther refused before the emperor to take back his writings and was declared an outlaw. | Luther's excommunication and the emperor's wish to restore religious unity | The elector of Saxony hid Luther from arrest, and his movement survived | protestant
the German Peasants' War | 1525 | Peasants in the German lands rose against their lords, citing the gospel in support of their demands. | Heavy dues owed to landlords and the reformers' language of Christian freedom | Luther sided with the princes, and the revolt was crushed with great loss of life | society
the English Act of Supremacy | 1534 | Parliament declared Henry VIII the supreme head of the Church of England. | The pope's refusal to annul Henry's marriage to Catherine of Aragon | England broke with Rome, and the crown seized the lands of the monasteries | protestant
the founding of the Jesuits | 1540 | Ignatius of Loyola's new religious order, sworn to obey the pope, devoted itself to education and missions. | Ignatius of Loyola's religious conversion and the wider movement for renewal within the Catholic Church | Catholic schools spread across Europe, and missionaries traveled to Asia and the Americas | catholic
the Council of Trent | 1545 | Catholic bishops reaffirmed traditional doctrine and reformed the training and discipline of the clergy. | The spread of Protestantism and calls for reform within the Catholic Church | Catholic teaching was clarified, and abuses such as absentee bishops and the sale of indulgences were curbed | catholic
the Peace of Augsburg | 1555 | The princes of the Holy Roman Empire won the right to choose Lutheranism or Catholicism for their lands. | Years of inconclusive war between the emperor and the Lutheran princes | The religious division of Germany became permanent, with Calvinists left out of the settlement | politics
the Edict of Nantes | 1598 | Henry IV granted French Protestants limited rights to worship and to hold fortified towns. | Decades of civil war between French Catholics and Huguenots | The French Wars of Religion ended, and royal authority recovered | politics
the Peace of Westphalia | 1648 | Treaties ended the Thirty Years' War and confirmed the German princes' control of government and religion in their own lands. | The exhaustion of all sides after thirty years of war in central Europe | Calvinism gained legal standing in the empire, and religion faded as a cause of war between European states | politics
Calvin's reform of Geneva | 1541 | John Calvin returned to Geneva and gave its church a strict discipline enforced by ministers and elders. | The city council's invitation to Calvin after Geneva's church had fallen into disorder | Geneva trained ministers who carried Calvinism to France, Scotland and the Netherlands | protestant
the Thirty Years' War | 1618 | A Bohemian revolt against the Habsburg emperor grew into a European war fought largely on German soil. | Religious and political tensions in the Holy Roman Empire that the Peace of Augsburg had left unsettled | Millions died in the German lands, and Catholic France fought the Catholic Habsburgs | politics
the European witch hunts | - | Courts across Europe tried about 100,000 people for witchcraft and executed tens of thousands, mostly women. | Belief in a pact with the Devil, religious conflict, and courts that used torture to get confessions | Trials declined in the later seventeenth century as judges came to doubt the evidence and restricted torture | society
""")

_topic("eu_absolutism", 3, "Absolutism & Constitutionalism", "After 1648 European states took two paths. In France, "
       "Prussia and Russia, monarchs gathered power in their own hands. In England and the Dutch Republic, "
       "representative bodies limited those who ruled.", """
the English Civil War | 1642 | Armies of Parliament and of King Charles I fought over who held final authority in England. | Charles I's attempts to tax and rule without Parliament, and disputes over religion | The king was executed in 1649, and England became a republic for a time | constitutional
the personal rule of Louis XIV | 1661 | The French king governed without a chief minister and concentrated power in the royal court at Versailles. | The disorder of the Fronde revolts during Louis's childhood | Great nobles came to court to seek offices, pensions and honors from the king | absolutism
the revocation of the Edict of Nantes | 1685 | Louis XIV ended the toleration of Protestantism in France. | Louis XIV's wish for a kingdom united under a single faith | Many thousands of skilled Huguenots fled to England, the Dutch Republic and Prussia | absolutism
the Glorious Revolution | 1688 | Parliament replaced the Catholic James II with William and Mary. | Fears that James II would restore Catholicism and rule without Parliament | The Bill of Rights limited the monarch, and Parliament's supremacy was secured | constitutional
the founding of St. Petersburg | 1703 | Peter the Great built a new capital on the Baltic coast. | Peter's drive to westernize Russia and to gain a seaport open to Europe | Russia turned toward Europe and became a Baltic power | east
the Peace of Utrecht | 1713 | Treaties ended the War of the Spanish Succession and barred the union of the French and Spanish crowns. | The alliance of European states against Louis XIV's attempt to place his grandson on the Spanish throne | A balance of power was established, and Britain gained territory and trading rights | absolutism
the Dutch Golden Age | - | The Dutch Republic became Europe's leading commercial and financial power under a government of merchant oligarchs. | Independence from Spain, a large merchant fleet and the bank and exchange of Amsterdam | Rivalry over trade led to naval wars with England | constitutional
the rise of Prussia | - | The Hohenzollern rulers built a disciplined army and an efficient bureaucracy out of scattered lands. | The devastation of the Thirty Years' War and the rulers' bargain with the Junker nobility | Prussia became a major military power in central Europe | east
the development of mercantilism | - | Governments tried to increase national wealth by exporting more than they imported and by controlling colonial trade. | The belief that the world's wealth was fixed and that states competed for their share of it | Colonial rivalries and trade wars intensified among the European powers | economy
the Agricultural Revolution | - | Farmers in Britain and the Low Countries raised output with new crop rotations, enclosed fields and selective breeding. | Growing markets for food, the enclosure of common fields and methods borrowed from Dutch farmers | More food supported a larger population, and villagers who lost common rights sought work in towns | economy
the partitions of Poland | 1772 | Russia, Prussia and Austria carved up the Polish-Lithuanian Commonwealth in three partitions. | A weak monarchy in which one noble deputy could block any law and neighbors interfered at will | Poland vanished from the map in 1795 and did not return as a state until 1918 | east
""")

_topic("eu_enlightenment", 4, "Scientific Revolution & Enlightenment", "Between Copernicus and Newton, Europeans "
       "learned to trust observation and mathematics over ancient authority. The philosophes then turned the same "
       "confidence in reason on government, religion and the economy.", """
the publication of Copernicus's sun-centered theory | 1543 | Copernicus argued that the Earth and the other planets circle the sun. | Difficulties in the old Earth-centered astronomy and the Renaissance recovery of ancient mathematics | The traditional picture of the universe was challenged, opening the Scientific Revolution | science
the trial of Galileo | 1633 | The Roman Inquisition condemned Galileo for defending the motion of the Earth. | Galileo's observations with the telescope and his public support for the Copernican system | Galileo was kept under house arrest for life, and his book stayed on the Index of banned works for two centuries | science
the publication of Newton's Principia | 1687 | Newton explained motion on Earth and in the heavens with three laws and universal gravitation. | The work of Copernicus, Kepler and Galileo on planetary motion and falling bodies | The universe came to be seen as governed by natural laws that reason could discover | science
the publication of Locke's Two Treatises of Government | 1689 | Locke argued that government rests on the consent of the governed and exists to protect natural rights. | The struggle between Parliament and the Stuart kings in England | Later thinkers and revolutionaries drew on the ideas of natural rights and consent | thought
the publication of The Spirit of the Laws | 1748 | Montesquieu argued that liberty is safest when power is divided among separate branches of government. | Admiration for England's limited monarchy and criticism of French absolutism | The separation of powers influenced later constitutions | thought
the publication of the Encyclopédie | 1751 | Diderot and other writers began a multivolume work that gathered knowledge and criticized superstition and intolerance. | The philosophes' confidence that reason and knowledge could improve society | Enlightenment ideas reached a wide reading public despite censorship | thought
the publication of The Social Contract | 1762 | Rousseau argued that legitimate authority comes from the general will of the people. | Rousseau's criticism of inequality and of governments founded on force or birth | Ideas of popular sovereignty inspired later democrats and revolutionaries | thought
the publication of The Wealth of Nations | 1776 | Adam Smith argued that free markets and the division of labor produce prosperity. | Criticism of mercantilist regulation of trade | Governments were urged to reduce restrictions on trade and industry | economy
the rule of the enlightened absolutists | - | Monarchs such as Frederick the Great of Prussia and Joseph II of Austria imposed reforms from above while keeping their power. | The appeal of Enlightenment ideas to rulers who wanted stronger, more efficient states | Religious toleration and legal reform advanced, but serfdom and absolute rule largely remained | politics
the publication of Bacon's Novum Organum | 1620 | Francis Bacon argued that knowledge of nature must be built up from observation and experiment. | Distrust of the reliance on Aristotle and on deductive logic in the universities | The inductive, experimental method became a foundation of modern science | science
Voltaire's campaign for toleration | - | Voltaire attacked religious persecution and the power of the clergy in pamphlets, letters and a treatise on tolerance. | The torture and execution of the Huguenot merchant Jean Calas | The verdict against Calas was overturned, and toleration became a leading Enlightenment cause | thought
""")

_topic("eu_revolution", 5, "The French Revolution & Napoleon", "Colonial wars left France deep in debt, and the "
       "attempt to raise taxes opened a revolution that destroyed the monarchy. Napoleon carried its laws across "
       "Europe at the point of a bayonet, and the victors of 1815 tried to put the old order back.", """
the Seven Years' War | 1756 | Britain and Prussia fought France, Austria and Russia in Europe, North America and India. | Rivalry between Britain and France over colonies and between Prussia and Austria over Silesia | Britain became the leading colonial power, and France was left deeply in debt | diplomacy
the storming of the Bastille | 1789 | A Paris crowd seized a royal fortress and prison. | Fear that the king would use troops against the new National Assembly, and the high price of bread | Royal authority in Paris collapsed, and revolt spread to the countryside | france
the Declaration of the Rights of Man and of the Citizen | 1789 | The National Assembly proclaimed liberty, equality before the law and the sovereignty of the nation. | Enlightenment ideas of natural rights and the collapse of the old order of privilege | The principles of the Revolution were set down and inspired reformers across Europe | france
the Haitian Revolution | 1791 | Enslaved people in France's richest colony rose and eventually won independence. | The brutality of plantation slavery and the example of the French Revolution's ideals | Haiti became independent in 1804, the first state founded by formerly enslaved people | atlantic
the Reign of Terror | 1793 | The Committee of Public Safety executed thousands of suspected enemies of the Revolution. | Foreign invasion, civil war in the Vendée and fear of counterrevolution | Robespierre was overthrown in 1794, and a more conservative government followed | france
the coup of Brumaire | 1799 | Napoleon Bonaparte overthrew the Directory and took power as First Consul. | The weakness and unpopularity of the Directory and Napoleon's military fame | Republican government gave way to the rule of one man | napoleon
the Napoleonic Code | 1804 | A single law code for France guaranteed equality before the law and property rights while restricting the rights of women. | The need to replace the patchwork of old regional and feudal laws | Legal equality for men spread to the lands France conquered | napoleon
the invasion of Russia | 1812 | Napoleon led a huge army to Moscow and lost most of it in the retreat. | Russia's withdrawal from the Continental System, which banned trade with Britain | Napoleon's enemies united and defeated him by 1814 | napoleon
the Congress of Vienna | 1815 | The great powers redrew the map of Europe after Napoleon's defeat. | The victors' wish to restore stability and to prevent another French bid for dominance | Old dynasties were restored, and a balance of power kept general peace for decades | diplomacy
the rise of Romanticism | - | Writers and artists turned from reason and classical rules to emotion, imagination, nature and the medieval past. | A reaction against Enlightenment rationalism and against the ugliness of early industry | Interest in folk traditions and national history fed the growth of nationalism | culture
the Continental System | 1806 | Napoleon forbade the lands under French control to trade with Britain. | Napoleon's inability to invade Britain after his fleet was destroyed at Trafalgar | Smuggling flourished, and enforcing the ban drew France into wars in Spain and Russia | napoleon
""")

_topic("eu_industry", 6, "Industrialization & Its Effects", "Steam power and factories began in Britain and spread "
       "across the continent. They created new cities, new classes and new ideas about who should own what, and "
       "governments slowly began to regulate the results.", """
the improvement of the steam engine by James Watt | 1769 | A separate condenser made the steam engine efficient enough to power factories. | The need to pump water from coal mines and to drive machinery | Factories no longer had to be built beside rivers | technology
the opening of the Liverpool and Manchester Railway | 1830 | The first railway to link two major cities with steam locomotives began service. | The need to move cotton and finished goods cheaply between a port and a factory city | Railway building boomed, cutting transport costs and raising demand for iron and coal | technology
the Factory Act | 1833 | Parliament limited the working hours of children in textile mills and appointed inspectors. | Public concern over the conditions of child workers | The state began to regulate industrial labor | reform
the repeal of the Corn Laws | 1846 | Britain ended its tariffs on imported grain. | Pressure from manufacturers and the urban middle class, sharpened by famine in Ireland | Britain moved toward free trade, and the Conservative Party split | reform
the publication of The Communist Manifesto | 1848 | Marx and Engels argued that history is driven by class struggle and called on workers to unite. | The poverty and insecurity of industrial workers | Socialist parties and labor movements later drew on Marxist ideas | ideas
the Great Exhibition | 1851 | Britain displayed its industrial products in the Crystal Palace in London. | Britain's lead in manufacturing and its pride in technological progress | Britain's position as the workshop of the world was advertised to all | technology
the growth of industrial cities | - | Towns such as Manchester grew rapidly and suffered from overcrowding, poor sanitation and pollution. | The movement of rural workers to factory jobs | Reformers pressed for public health measures such as sewers and clean water | society
the rise of the middle class | - | Factory owners, merchants and professionals grew in number, wealth and political influence. | The expansion of industry, trade and the professions | Ideals of domesticity and self-help shaped nineteenth-century culture | society
the Second Industrial Revolution | - | Steel, chemicals, electricity and petroleum transformed production in the later nineteenth century. | New processes such as Bessemer steelmaking and the application of science to industry | Germany and the United States caught up with Britain and took the lead in newer industries such as chemicals | technology
the Concert of Europe | - | The great powers met in congresses and agreed to act together to keep the settlement of 1815 and put down revolution. | Fear among the victors over Napoleon that revolution and French power might return | Austrian troops crushed a liberal revolt in Naples, and the powers approved French intervention in Spain | politics
the Chartist movement | 1838 | British workers petitioned Parliament for the vote for all men, the secret ballot and pay for its members. | Anger that the Reform Act of 1832 had left men without property without the vote | Parliament rejected the petitions, but most of the Charter's demands became law in later decades | reform
""")

_topic("eu_nationalism", 7, "Nationalism, Unification & Empire", "After 1848 nationalism passed from the hands of "
       "liberals into those of statesmen. Italy and Germany were made by war and diplomacy, and the powers carried "
       "their rivalry into Africa and Asia.", """
the revolutions of 1848 | 1848 | Uprisings across France, the German states, Italy and the Austrian Empire demanded constitutions and national self-rule. | Economic hardship and the demands of liberals and nationalists | Most of the revolts were crushed, but serfdom ended in Austria and rulers learned to use nationalism themselves | revolt
the Crimean War | 1853 | Britain, France and the Ottoman Empire fought Russia on the shores of the Black Sea. | Russia's pressure on the weakening Ottoman Empire | The cooperation among the great powers that dated from Vienna broke down | wars
the publication of On the Origin of Species | 1859 | Darwin argued that species change over time through natural selection. | Darwin's observations as a naturalist and earlier ideas about population and geology | Traditional religious beliefs were challenged, and some writers applied the struggle for survival to human society | ideas
the emancipation of the Russian serfs | 1861 | Tsar Alexander II ended serfdom, giving millions of Russian peasants their legal freedom. | Russia's defeat in the Crimean War, which exposed its backwardness | Peasants gained legal freedom but stayed poor and burdened with payments for land | reform
the unification of Italy | 1861 | The Kingdom of Italy was proclaimed under the king of Piedmont-Sardinia. | Cavour's diplomacy in the north and Garibaldi's campaign in the south | The pope refused for decades to recognize the new Italian kingdom | unification
the unification of Germany | 1871 | The German Empire was proclaimed at Versailles under the Prussian king. | Bismarck's wars against Denmark, Austria and France | A powerful new state upset the European balance of power | unification
the Berlin Conference | 1884 | European powers set rules for claiming territory in Africa. | Competition among European states for colonies and resources | The race for claims quickened, and by 1914 nearly all of Africa was under European rule | empire
the Dreyfus Affair | 1894 | A Jewish officer in the French army was wrongly convicted of treason, dividing France for a decade. | Antisemitism and the army's refusal to admit its error | The French Republic asserted itself against the church and the army, and Zionism gained support | politics
the new imperialism | - | European states rapidly took control of most of Africa and much of Asia. | Industrial demand for raw materials and markets, national rivalry, and new weapons and medicines | Colonized peoples were subjected to foreign rule, and tensions among the powers grew | empire
the Russian Revolution of 1905 | 1905 | Strikes, mutinies and peasant risings forced Tsar Nicholas II to promise civil liberties and an elected Duma. | Defeat in the war with Japan and the shooting of peaceful petitioners on Bloody Sunday | The tsar kept most of his power, soon limited the Duma, and discontent remained | revolt
the campaign for women's suffrage | - | Women organized to demand the vote, some by petition and others, like Britain's suffragettes, by militant protest. | Laws that denied women the vote while reform acts extended it to more and more men | Britain gave the vote to many women over thirty in 1918 and on equal terms with men in 1928 | politics
""")

_topic("eu_wwi", 8, "World War I & Its Aftermath", "A war expected to last months lasted four years and destroyed "
       "four empires. The peace that followed satisfied almost no one, and within a decade revolution, inflation and "
       "depression had shaken faith in liberal government.", """
the assassination of Archduke Franz Ferdinand | 1914 | A Bosnian Serb nationalist killed the heir to the Austro-Hungarian throne in Sarajevo. | Slavic nationalism in the Balkans and resentment of Austrian rule in Bosnia | The alliance system turned a regional crisis into a general war | war
the Battle of the Somme | 1916 | British and French forces attacked German lines and suffered enormous losses for little ground. | The stalemate of trench warfare on the Western Front | The battle became a symbol of the futility of industrial warfare | war
the Bolshevik Revolution | 1917 | Lenin's party seized power in Russia. | Military defeat, food shortages and the weakness of the Provisional Government | Russia left the war, and the first communist state was founded | russia
the Treaty of Versailles | 1919 | The peace settlement blamed Germany for the war and imposed reparations and losses of territory. | The Allies' wish to punish and weaken Germany | Lasting German resentment undermined the Weimar Republic | peace
the founding of the League of Nations | 1920 | An international body was created to settle disputes and prevent war. | Wilson's Fourteen Points and horror at the cost of the war | The League proved too weak to stop aggression in the following decade | peace
the March on Rome | 1922 | Mussolini's Fascists threatened the Italian capital, and the king made him prime minister. | Postwar disorder, fear of socialism and disappointment with the peace settlement | Italy became the first fascist dictatorship | dictators
the German hyperinflation | 1923 | The German currency lost nearly all its value. | The printing of money to meet war debts, reparations and the cost of resisting the French occupation of the Ruhr | Middle-class savings were wiped out, and faith in the Weimar Republic weakened | economy
the Great Depression | 1929 | A worldwide economic collapse brought mass unemployment. | The Wall Street crash and the withdrawal of American loans from Europe | Extremist parties gained support, especially in Germany | economy
the collectivization of Soviet agriculture | - | Stalin forced peasants onto farms controlled by the state. | Stalin's drive to industrialize rapidly and to control the food supply | Millions died in famine, especially in Ukraine | russia
the New Economic Policy | 1921 | Lenin replaced the seizure of grain with a tax and allowed peasants and small traders to sell for profit. | Famine, economic collapse and the sailors' rising at Kronstadt after the civil war | Output recovered to prewar levels before Stalin ended the policy in 1928 | russia
the Great Purge | - | Stalin's secret police arrested and shot hundreds of thousands, among them Old Bolsheviks and most senior army commanders. | Stalin's drive to destroy rivals and suspected enemies, with the murder of Kirov as the occasion | The Red Army lost most of its senior commanders a few years before Germany invaded | dictators
""")

_topic("eu_wwii", 8, "Dictators & World War II", "Hitler dismantled the peace settlement step by step while the "
       "democracies gave way. The war he began killed tens of millions, among them six million Jews murdered in the "
       "Holocaust, and left Europe divided between two outside powers.", """
the appointment of Hitler as chancellor | 1933 | The leader of the Nazi Party took office and soon established a dictatorship. | The Depression, the Nazis' gains in elections and conservatives' belief that they could control Hitler | Democracy in Germany was destroyed | rise
the Nuremberg Laws | 1935 | German Jews were stripped of citizenship and forbidden to marry non-Jews. | Nazi racial ideology and antisemitism | Persecution of Jews was written into law, a step toward the Holocaust | holocaust
the Spanish Civil War | 1936 | Nationalist forces under Franco fought and defeated Spain's elected republican government. | A military revolt against the Republic's reforms, aided by Germany and Italy | Franco established a dictatorship that lasted for decades | rise
the Munich Agreement | 1938 | Britain and France allowed Germany to annex the Sudetenland of Czechoslovakia. | The policy of appeasement and the desire to avoid another war | Hitler was emboldened and took the rest of Czechoslovakia the next year | road
the Nazi-Soviet Pact | 1939 | Germany and the Soviet Union agreed not to attack each other and secretly divided eastern Europe. | Hitler's wish to avoid a war on two fronts and Stalin's distrust of the West | Germany invaded Poland, and the Second World War began | road
the Wannsee Conference | 1942 | Nazi officials coordinated the plan to murder the Jews of Europe. | The regime's decision to move from persecution and mass shootings to systematic extermination | Deportations to death camps such as Auschwitz accelerated | holocaust
the Battle of Stalingrad | 1942 | Soviet forces surrounded and destroyed a German army on the Volga. | Hitler's drive toward the oil of the Caucasus | The German advance in the east was reversed | war
the D-Day landings | 1944 | Allied forces invaded German-occupied France across the English Channel. | The Allies' agreement to open a second front in western Europe | France was liberated, and Germany was pressed from both west and east | war
the Yalta Conference | 1945 | Roosevelt, Churchill and Stalin planned the occupation of Germany and the future of eastern Europe. | The approaching defeat of Germany and the Red Army's presence in eastern Europe | Disputes over Poland and eastern Europe fed the Cold War | peace
the fall of France | 1940 | German armored forces broke through the Ardennes and defeated France in six weeks. | A German thrust around the Maginot Line and a French command slow to react | Germany occupied northern and western France, and a French government at Vichy collaborated | war
""")

_topic("eu_coldwar", 9, "Cold War & Contemporary Europe", "For forty years an armed border ran through the middle of "
       "Europe. West of it, states rebuilt, built welfare systems and joined their economies. East of it, Soviet "
       "control held until 1989 and then collapsed within months.", """
the Marshall Plan | 1948 | The United States gave billions of dollars to rebuild the economies of western Europe. | Fear that poverty would strengthen communist parties in western Europe | The aid sped a recovery already under way and tied western Europe more closely to the United States | division
the founding of NATO | 1949 | The United States, Canada and western European states formed a military alliance. | The Soviet blockade of Berlin and fear of Soviet expansion | Europe was divided between two armed alliances | division
the Hungarian uprising | 1956 | Hungarians rose against Soviet control, and Soviet tanks crushed the revolt. | Hopes raised by Khrushchev's criticism of Stalin | The limits of reform within the Soviet bloc were made clear | soviet
the Treaty of Rome | 1957 | Six western European states created the European Economic Community. | The wish to bind France and West Germany together and to widen markets | Economic integration began that later produced the European Union | integration
the building of the Berlin Wall | 1961 | East Germany sealed its border with West Berlin. | The flight of millions of East Germans to the West | The wall became the chief symbol of a divided Europe | division
the Prague Spring | 1968 | Czechoslovak leaders tried to create a more open socialism before a Soviet-led invasion ended the reforms. | Demands for freer speech and economic reform within Czechoslovak communism | The Soviet Union claimed the right to intervene in any socialist state | soviet
the rise of Solidarity | 1980 | An independent trade union won mass support among Polish workers. | Rising food prices and resentment of communist rule in Poland | The Communist Party's claim to speak for the workers was undermined | soviet
the fall of the Berlin Wall | 1989 | East Germany opened its border, and crowds began tearing down the wall. | Gorbachev's refusal to use force to prop up the governments of eastern Europe | Communist governments collapsed across eastern Europe, and Germany was reunified the next year | collapse
the Maastricht Treaty | 1992 | Members of the European Community created the European Union and planned a common currency. | The end of the Cold War and the wish to tie a reunified Germany into Europe | The euro was introduced, and the Union later expanded eastward | integration
the independence of Algeria | 1962 | France gave up Algeria, which it had ruled as part of France itself, after eight years of war. | A nationalist war that France could not win and that had already brought down one republic | About 800,000 European settlers left for France within the year | empire
the dissolution of the Soviet Union | 1991 | The Soviet Union broke up into fifteen independent states. | Economic stagnation, national movements in the republics and a failed coup by communist hard-liners | The Cold War ended, and the former Soviet republics turned toward market economies | collapse
""")

# --------------------------------------------------------------------------- source passages

_SRC = "A historian's interpretation, written for this practice set"


def _src(first_skill, body, easy, medium, hard):
    stim = passage(body, title=_SRC)
    pools = {"easy": [Item(*easy, stim)], "medium": [Item(*medium, stim)], "hard": [Item(*hard, stim)]}

    def eu_sources(rng, d):
        it = rng.choice(pools[d])
        return text(rng, it.prompt, it.right, list(it.wrong), sub="source_analysis", why=it.why, est=90,
                    tags=["european_history", "source_analysis"], stim=it.stim, qtype="passage_reading")
    eu_sources.pool_sizes = {d: 1 for d in pools}
    return first_skill, eu_sources



SOURCES = dict([
    _src("eu_renaissance",
         "It is easy to tell the story of the Renaissance as though Italians woke one morning and found the Middle "
         "Ages over. They did not. Petrarch, who is usually named the first humanist, was a cleric who lived on "
         "church incomes, and most of the scholars who followed him earned their bread as secretaries and tutors in "
         "courts and chanceries. What they changed was the syllabus. In place of the logic and theology of the "
         "universities they taught grammar, rhetoric, history and moral philosophy from Roman and, later, Greek "
         "authors, on the theory that a man who wrote and spoke well would also govern well. The printing press "
         "then carried that syllabus north of the Alps, where Erasmus applied its methods to the text of the New "
         "Testament.",
         ("What is the main argument of the passage?",
          "Humanism was a change in what educated people studied, not a sudden break with the medieval world",
          [("Humanists rejected the church and refused to work for it", "Petrarch is described as living on church incomes."),
           ("The Renaissance began north of the Alps, in the workshops of the printers, and only later spread south to Italy", "The passage has printing carry it north from Italy."),
           ("The universities led the revival of Greek and Roman authors", "Humanists are said to have replaced the university syllabus.")],
          "The author denies a sudden awakening and locates the change in the subjects humanists taught."),
         ("The humanists' belief, described in the passage, that eloquence prepares a man to govern is best described as an example of",
          "civic humanism",
          [("scholasticism", "That was the university method of logic and theology the humanists set aside."),
           ("mercantilism", "That is a later theory of trade and national wealth."),
           ("the divine right of kings", "That doctrine concerns the source of a monarch's authority.")],
          "Civic humanism held that classical learning should serve public life."),
         ("Which later development best supports the author's point about Erasmus?",
          "Reformers used new editions of Scripture to question long-accepted church teachings",
          [("Machiavelli advised princes to judge their actions by results", "That concerns politics, not the text of Scripture."),
           ("Portuguese captains used ancient geography to plan a sea route around Africa to India", "Exploration is unrelated to the study of texts."),
           ("Italian painters adopted the rules of linear perspective", "That is a development in art, not in biblical scholarship.")],
          "Humanist methods applied to the Bible gave reformers grounds to dispute traditional readings.")),
    _src("eu_reformation",
         "Luther was not the first to say that the church needed reform, and he was far from the most radical. Jan "
         "Hus had said much the same a century earlier and was burned for it. The difference in 1517 lay less in "
         "the message than in the circumstances. The Holy Roman Empire was a patchwork of principalities, "
         "bishoprics and free cities whose princes resented money flowing to Rome and had little wish to "
         "strengthen a Habsburg emperor. A printing industry already existed and wanted material that would sell. "
         "Luther wrote in plain, forceful German, and within weeks of their translation his theses were being read "
         "across Germany. A heretic with a prince's protection and a publisher is a different problem from a "
         "heretic alone.",
         ("According to the passage, why did Luther succeed where earlier reformers had failed?",
          "Political division and the printing press gave him protection and an audience",
          [("His ideas were far more radical than those of earlier reformers", "The passage says he was far from the most radical."),
           ("The emperor and the pope both supported him against the German princes and bishops", "The emperor appears as someone the princes did not wish to strengthen."),
           ("The pope agreed to most of his demands within three years", "Nothing in the passage says the pope gave way.")],
          "The author points to the princes and the printers, not to the novelty of the message."),
         ("Which prince's action best illustrates the protection the passage describes?",
          "Frederick of Saxony hid Luther in the Wartburg castle after the Diet of Worms",
          [("Charles V declared Luther an outlaw and banned his writings in the Edict of Worms", "That was the emperor acting against Luther."),
           ("Henry VIII had himself declared head of the Church of England", "That was an English matter and came later."),
           ("Philip II sent an armada against Protestant England", "That was a Catholic king's campaign decades later.")],
          "Frederick the Wise sheltered Luther, which let the movement survive its condemnation."),
         ("The settlement that most directly confirmed the princes' role as the passage describes it was",
          "the Peace of Augsburg, which let each prince choose his state's religion",
          [("the Council of Trent, which restated Catholic doctrine and reformed the clergy", "Trent was a council of the church, not a grant to princes."),
           ("the Edict of Nantes, which tolerated the Huguenots", "That settlement concerned France, not the German princes."),
           ("the Act of Supremacy, which bound the English clergy", "That law applied to England alone.")],
          "Augsburg in 1555 wrote the princes' choice of religion into imperial law.")),
    _src("eu_absolutism",
         "Louis XIV is supposed to have said that he was the state, and historians once took him at his word. The "
         "record of his government suggests something more modest. France had no single law code, no uniform "
         "taxes and no police worth the name. Royal orders were carried out by officials who had bought their "
         "posts and could hand them on like property, and in the provinces the king's intendants got results chiefly by "
         "bargaining with the nobles and town councils whose cooperation they needed. Versailles was not a cage "
         "for the aristocracy so much as a marketplace where pensions, commands and church livings were traded "
         "for loyalty. Louis ruled with his elites far more than he ruled over them.",
         ("Which statement best expresses the author's view of Louis XIV's government?",
          "It depended on cooperation with privileged groups more than on command",
          [("It gave the king direct and complete control over every province of France", "The passage lists limits on royal power."),
           ("It was run by an elected assembly of nobles and townsmen", "No elected assembly is mentioned."),
           ("It collapsed because the nobles refused to attend court", "The passage has nobles seeking favors at court.")],
          "The final sentence states the thesis: Louis ruled with his elites."),
         ("The author's description of posts that were bought and handed on like property refers to the practice known as",
          "venality of office",
          [("mercantilism", "That is a policy about trade and bullion."),
           ("enlightened absolutism", "That names reforming monarchs of the next century."),
           ("the intendant system", "Intendants were appointed and could be recalled by the crown.")],
          "The sale of offices, or venality, raised money for the crown and made a public post a kind of private property."),
         ("Which fact would most weaken the author's argument?",
          "Provincial nobles who opposed royal tax edicts were routinely overruled and ignored",
          [("Nobles at Versailles competed for the honor of handing the king his shirt as he dressed", "That fits a court where favor was traded for loyalty."),
           ("Tax rates differed widely from one French province to another", "The passage itself says taxes were not uniform."),
           ("Intendants regularly sought the consent of provincial estates", "That would support the picture of bargaining.")],
          "If nobles were simply overruled, government by bargaining would be a poor description.")),
    _src("eu_enlightenment",
         "The Enlightenment was carried on in drawing rooms as much as in print, and the drawing rooms belonged to "
         "women. Madame Geoffrin in Paris chose her guests, set the topics and paid allowances to d'Alembert and "
         "other writers out of her own purse. Yet the philosophes who dined at her table rarely extended their "
         "arguments to her sex. Rousseau, the great critic of inequality, held that a girl's education should fit "
         "her to please a husband. When Mary Wollstonecraft answered him in 1792, she did not need a new "
         "philosophy. She took the principle the philosophes had already stated, that reason is common to all "
         "human beings, and asked why it stopped at the nursery door.",
         ("The passage's main point about the philosophes is that they",
          "relied on women's support but seldom applied their principles to women",
          [("refused to attend gatherings organized by women or to accept their money", "The passage has them dining at Madame Geoffrin's table."),
           ("argued that reason belonged to educated men of rank alone", "They are said to have called reason common to all."),
           ("agreed with Wollstonecraft about the education of girls", "Rousseau is given as holding the opposite view.")],
          "The contrast is between what the salons gave the philosophes and what the philosophes conceded."),
         ("The gatherings described in the first two sentences are known as",
          "salons",
          [("academies", "Those were learned societies chartered by rulers."),
           ("coffeehouses", "Those were public places of business, not private homes."),
           ("Masonic lodges", "Those were fraternal societies that mostly excluded women.")],
          "Salons were private gatherings, usually hosted by wealthy women, where writers met patrons."),
         ("Which earlier event most resembles Wollstonecraft's method as the passage describes it?",
          "Olympe de Gouges rewrote the Declaration of the Rights of Man to include women",
          [("Catherine the Great bought the library of Diderot and paid him to keep it", "That is patronage, not turning a principle on its authors."),
           ("Joseph II granted toleration to Protestants and Jews in the Habsburg lands", "That is a ruler's reform, not an argument from principle."),
           ("Diderot and d'Alembert brought out the first volume of the Encyclopédie", "That is publishing, not turning a principle on its authors.")],
          "De Gouges, like Wollstonecraft, took a universal principle and asked why women were left out.")),
    _src("eu_revolution",
         "The deputies of the Third Estate who came to Versailles in May 1789 had not come to abolish anything. "
         "Most were lawyers and officeholders, and the lists of grievances they carried asked for regular meetings "
         "of the Estates and a fairer share of taxes. What turned reform into revolution over that summer was a "
         "set of accidents and fears. The king dithered and then moved troops. Two bad harvests had made bread in "
         "Paris dear. In the countryside rumors spread of a plot by the nobles to starve the people and burn the "
         "crops, and peasants answered by burning manor records. On the night of 4 August the Assembly gave up "
         "feudal dues largely because it could think of no other way to stop them.",
         ("What does the author argue about the deputies of 1789?",
          "They were pushed toward radical measures by events they had not planned",
          [("They arrived at Versailles determined to abolish both the monarchy and the nobility", "The passage says they had not come to abolish anything."),
           ("They ignored the unrest in Paris and in the countryside", "The Assembly is shown reacting to that unrest."),
           ("They were mostly peasants who resented feudal dues", "They are described as lawyers and officeholders.")],
          "The author stresses accidents and fears over any original plan."),
         ("The rural panic described in the passage is known as",
          "the Great Fear",
          [("the Reign of Terror", "That was the government's campaign of 1793 and 1794."),
           ("the Fronde", "That was a revolt of the previous century."),
           ("the Vendée", "That was a counterrevolutionary rising in western France.")],
          "The Great Fear of July and August 1789 was the wave of rural panic and attacks on manors."),
         ("Which piece of evidence would best support the author's interpretation?",
          "The grievance lists of 1789 proposed reforms and did not call for an end to the monarchy",
          [("Pamphlets of 1788 called for a republic on the Roman model", "That would suggest revolution was intended from the start."),
           ("The deputies had drafted a plan to end feudalism before May", "That would contradict the claim that they acted under pressure."),
           ("Peasants in 1789 paid lighter dues than their grandparents had", "That concerns the causes of unrest, not the deputies' aims.")],
          "Grievance lists that stop at reform fit the claim that the deputies came to mend, not to overthrow.")),
    _src("eu_industry",
         "Did the first generation of factory workers live better or worse than their parents? Historians have "
         "argued the point for a century, and the answer depends on what is counted. Wages, measured against the "
         "price of bread and rent, hardly moved in Britain between 1780 and the 1830s and rose steadily only after "
         "that. But a wage does not record the fourteen-hour day, the loss of the garden plot, or the discipline "
         "of the factory bell imposed on people who had once set their own pace. Nor does it record the cholera "
         "and typhoid that spread through the crowded, undrained streets of Manchester and Liverpool, or what "
         "Chadwick's sanitary report of 1842 set out in figures: how long a laborer could expect to live depended "
         "on where he lived. People were paid more to live shorter lives in dirtier places.",
         ("The author's position in the debate described is that",
          "wage figures alone give too favorable a picture of workers' lives",
          [("workers' wages fell throughout the nineteenth century", "The passage says wages rose steadily after the 1830s."),
           ("factory work improved the health of laborers' children", "The passage reports disease and shorter lives in the cities."),
           ("the question cannot be studied because no records survive", "The author cites wages, hours and a sanitary report.")],
          "The author accepts the wage evidence but lists what it leaves out."),
         ("Which reform most directly addressed the conditions in the towns that the passage describes?",
          "The Public Health Act of 1848, which promoted sewers and clean water",
          [("The Reform Act of 1832, which widened the vote", "That changed who could vote, not sanitation."),
           ("The repeal of the Corn Laws, which lowered grain tariffs", "That affected food prices, not disease in cities."),
           ("The Poor Law of 1834, which sent those who sought relief to workhouses", "That concerned relief for the poor, not public health.")],
          "Edwin Chadwick's sanitary campaign led to the 1848 act on drainage and water supply."),
         ("A historian who disagreed with the author would most likely point out that",
          "one well-known estimate has real wages nearly doubling between 1819 and 1851",
          [("factory owners fined workers who arrived after the bell", "That supports the author's point about discipline."),
           ("cholera struck the industrial towns in 1832 and 1848", "That supports the author's point about health."),
           ("handloom weavers saw their earnings collapse as power looms spread after 1820", "That is evidence of hardship, not improvement.")],
          "Lindert and Williamson's wage series is the best-known evidence for the view that living standards rose.")),
    _src("eu_nationalism",
         "Bismarck did not set out to make Germany. He set out to make Prussia safe, and he disliked the liberals "
         "who had talked about a German nation in 1848. What he saw more clearly than they did was that "
         "nationalism was a force a conservative could borrow. Three short wars removed Austria from German "
         "affairs and brought the southern states in, and the empire proclaimed in 1871 kept the Prussian king, "
         "the Prussian army and a chancellor answerable to the emperor alone. Then Bismarck gave every adult man "
         "the vote for the Reichstag, reckoning that peasants would vote as their landlords wished. On that point "
         "he was wrong. Within twenty years the socialists were winning more votes than any other party in "
         "Germany.",
         ("Which statement best summarizes the passage?",
          "Bismarck used nationalism to preserve Prussian conservative power, with results he did not foresee",
          [("Bismarck unified Germany to fulfill the liberal program of 1848", "The passage says he disliked those liberals."),
           ("Bismarck opposed German unification and was forced to accept it", "He is shown directing the wars that produced it."),
           ("Bismarck unified Germany by creating a parliament that controlled the army and could dismiss the chancellor", "The chancellor answered to the emperor alone.")],
          "The author presents unification as a conservative use of nationalism that later escaped its maker."),
         ("Bismarck's approach to politics, as the passage describes it, is usually called",
          "Realpolitik",
          [("laissez-faire", "That names a hands-off economic policy."),
           ("Romanticism", "That was a movement in art and literature."),
           ("Zionism", "That was the movement for a Jewish national home.")],
          "Realpolitik means pursuing practical goals of power without regard to ideology."),
         ("How did Bismarck respond to the growth of the party mentioned in the final sentence?",
          "He banned socialist organizations and introduced state insurance for workers",
          [("He gave socialist leaders seats in the Prussian cabinet", "He treated the socialists as enemies of the state."),
           ("He abolished the Reichstag, ruled by decree and restored the vote to landowners alone", "The Reichstag continued to sit and to be elected."),
           ("He took the vote away from men who owned no property", "Universal male suffrage for the Reichstag remained.")],
          "The Anti-Socialist Laws of 1878 were paired with sickness, accident and old-age insurance in the 1880s.")),
    _src("eu_wwi",
         "The peace of 1919 has been blamed for almost everything that followed it, and some of the blame is "
         "misplaced. Germany lost about a tenth of its people and an eighth of its land, which was less than it "
         "had taken from Russia the year before. The reparations bill was large, but Germany paid only a fraction "
         "of it, and much of that with borrowed American money. The real weakness of the settlement was not that "
         "it was harsh. It was that it left Germany humiliated and intact at the same time: the strongest economy "
         "on the continent, ringed to the east by small new states, with neither the United States nor Russia "
         "committed to defending the result.",
         ("What is the author's main claim about the Treaty of Versailles?",
          "Its flaw was leaving Germany resentful yet still strong, with no one to enforce it",
          [("It was so severe that Germany was left permanently unable to recover or to threaten its neighbors", "The author calls Germany the strongest economy on the continent."),
           ("It was fair, and Germans accepted it without complaint", "The author says Germany was left humiliated."),
           ("It failed because Germany paid every mark of reparations", "The passage says only a fraction was paid.")],
          "The author denies that the treaty was simply too harsh and names the combination of humiliation and strength."),
         ("The treaty the author compares with Versailles in the second sentence is",
          "the Treaty of Brest-Litovsk",
          [("the Treaty of Saint-Germain-en-Laye", "That was the Allies' 1919 peace with Austria, not a German treaty."),
           ("the Peace of Utrecht", "That ended the War of the Spanish Succession."),
           ("the Treaty of Tordesillas", "That divided overseas claims between Spain and Portugal.")],
          "Germany imposed Brest-Litovsk on Russia in March 1918, taking vast territories."),
         ("Which event of the 1930s best illustrates the weakness the author identifies?",
          "German troops reoccupied the Rhineland and met no military response",
          [("Stalin forced Soviet peasants onto collective farms and seized their grain", "That was internal Soviet policy."),
           ("Mussolini signed a treaty with the pope", "That concerned church and state in Italy."),
           ("Britain abandoned the gold standard", "That was a response to the Depression.")],
          "The unopposed remilitarization of 1936 showed that no power would enforce the settlement.")),
    _src("eu_wwii",
         "Appeasement has become a word of abuse, and the men who practiced it are remembered as fools. They were "
         "not. In 1938 the British chiefs of staff warned the cabinet that the country was not ready for war and "
         "that London lay open to attack from the air, and several of the dominions made it plain that they did "
         "not want to fight for Czechoslovakia. Voters remembered "
         "the Somme. Many thought, besides, that Germany had a fair case: three million German speakers had been "
         "placed under Czech rule without being asked. What Chamberlain got wrong was not the arithmetic of 1938. "
         "It was the man across the table. He took Hitler for a statesman with limited aims who could be "
         "satisfied, and by March 1939, when German troops entered Prague, that belief was finished.",
         ("The author's judgment of appeasement is that it was",
          "a reasonable policy built on a mistaken reading of Hitler",
          [("a cowardly policy that no sensible person supported", "The author gives the military and political reasons for it."),
           ("a success that kept Europe at peace for a decade", "War came within a year of Munich."),
           ("a plan devised by the dominions and forced on Britain", "The dominions are cited only as unwilling to fight.")],
          "The author defends the reasoning of 1938 but says Chamberlain misjudged Hitler's aims."),
         ("The German speakers mentioned in the passage lived mainly in the region called",
          "the Sudetenland",
          [("the Rhineland", "That is German territory along the French border."),
           ("Alsace-Lorraine", "That region lies between France and Germany."),
           ("the Polish Corridor", "That was Polish territory separating East Prussia from Germany.")],
          "The Sudetenland was the border region of Czechoslovakia ceded to Germany at Munich."),
         ("Why does the author treat the entry into Prague as the end of appeasement?",
          "It showed Hitler taking a land whose people were Czechs, not Germans, so his aims were not limited",
          [("It was the first time Germany had broken the Treaty of Versailles", "Germany had broken it repeatedly since 1935."),
           ("It brought the Soviet Union into a military alliance with Germany against the western democracies", "The pact with Stalin came later, in August 1939."),
           ("It led Britain to declare war on Germany that same week", "Britain declared war in September, after the invasion of Poland.")],
          "Seizing the Czech lands could not be justified by self-determination, which destroyed the premise of appeasement.")),
    _src("eu_coldwar",
         "The founders of the European Community liked to speak of peace, and peace was part of it. But the "
         "bargain struck in the 1950s was practical. France wanted control over the coal and steel of the Ruhr "
         "without the cost of occupying it. West Germany, six years after defeat, wanted to be treated as an "
         "equal. Pooling the two industries under a shared authority gave each what it needed, and the common "
         "market of 1957 extended the arrangement to trade in general. Britain stayed out, judging its "
         "Commonwealth and its American tie more valuable, and spent the 1960s asking to be let in. The Community "
         "grew because membership paid, and that has been both its strength and the limit of the loyalty it "
         "commands.",
         ("According to the passage, European integration began mainly because",
          "it served the separate national interests of France and West Germany",
          [("the United States required it as a condition of military aid", "The passage does not mention any American requirement."),
           ("Britain proposed it as a way to lead the continent", "Britain is described as staying out."),
           ("voters in each country demanded a single European state", "The passage describes a bargain among governments.")],
          "The author calls the bargain practical and lists what each country gained."),
         ("The arrangement for pooling two industries described in the passage was",
          "the European Coal and Steel Community",
          [("the Organization for European Economic Co-operation", "That body shared out Marshall aid; it pooled no industries."),
           ("the Warsaw Pact", "That was the Soviet bloc's military alliance."),
           ("Comecon", "That was the Soviet bloc's economic organization.")],
          "The Schuman Plan of 1950 led to the Coal and Steel Community of six states."),
         ("Which later development best illustrates the \"limit\" mentioned in the final sentence?",
          "Voters in several member states rejected treaties that deepened the union",
          [("Spain, Portugal and Greece all applied to join the Community after their dictatorships fell", "New members joining shows its attraction."),
           ("Members removed passport checks at shared borders", "That is an example of deeper integration."),
           ("The Community adopted a common agricultural policy", "That is an example of members sharing benefits.")],
          "Referendum defeats show support that depends on advantage, as the author suggests.")),
])

FAMILIES = {}
for _skill in TOPICS:
    _fns = _make(_skill) + ([SOURCES[_skill]] if _skill in SOURCES else [])
    FAMILIES[_skill] = {d: list(_fns) for d in ("easy", "medium", "hard")}

# One map of real places: the European Union's growth, on Europe's borders since 1993, which the outlines have.
# Maps of earlier Europe need borders the data lacks (map_figures.py).
from . import map_figures as _mf  # noqa: E402

# The map shares a place with the topic's first family, so that about one question in nine of the topic shows it.
mf_union_grows = _mf.mixed("mf_union_grows", _mf.mf_eu_growth, FAMILIES["eu_coldwar"]["easy"][0])
for _d in ("easy", "medium", "hard"):
    FAMILIES["eu_coldwar"][_d].append(mf_union_grows)

_UNIT_NAMES = {1: "Renaissance & Exploration, c. 1450–1648", 2: "Age of Reformation, c. 1450–1648",
               3: "Absolutism & Constitutionalism, c. 1648–1815", 4: "Scientific, Philosophical & Political Developments",
               5: "Conflict, Crisis & Reaction in the Late 18th Century", 6: "Industrialization & Its Effects",
               7: "19th-Century Perspectives & Political Developments", 8: "20th-Century Global Conflicts",
               9: "Cold War & Contemporary Europe"}
UNITS = [(f"eu_u{u}", f"Unit {u} · {name}", [s for s, (su, _, _) in TOPICS.items() if su == u])
         for u, name in _UNIT_NAMES.items()]
