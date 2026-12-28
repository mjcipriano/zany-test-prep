# Fact checks: AP European History by topic (v3.21)

Read on 28 December 2026. "W:" is the English Wikipedia article, its raw text opened and searched for the claim. "PG" is a Project
Gutenberg file, cut by script. "S:" is the summary of a web search only: the page itself could not be opened from here.

## The course description

*AP European History Course and Exam Description, effective Fall 2026* (V.1), the PDF on apcentral.collegeboard.org, its topic pages
for units 1 to 9: 88 topics, listed in `content/coverage/apeuro.json`. "Contextualizing", "Causation", "Comparison" and "Continuity" topics repeat the
key concepts of their unit, and their lists name pieces that ask for context or causes across the unit.

## Texts (`tools/content_gen/topics_apeuro.py`)

Each stretch between cuts was found again in the file by script; the stretches are saved in `tools/tests/data/topics_apeuro_sources.json` and
compared in `tools/tests/test_topics_apeuro.py`.

| Set | Text, translator, first publication | Read at |
|---|---|---|
| folly-monks | Erasmus, The Praise of Folly; John Wilson, 1668 | PG 9371 |
| ferdinand-new-prince | Machiavelli, The Prince, ch. XXI; W. K. Marriott, 1908 | PG 1232 |
| gama-calicut | Journal of the First Voyage of Vasco da Gama; E. G. Ravenstein, 1898 | PG 46440 |
| grotius-seas | Grotius, The Freedom of the Seas, ch. I; R. V. D. Magoffin, 1916 | PG 75962 |
| las-casas-islands | Las Casas, A Brief Account; anonymous English translation with an anti-Catholic title page ("Popery Truly Display'd"). The file does not print its year, so the credit says "of the 1600s" | PG 20321 |
| orange-anabaptists | William of Orange, 16 July 1578, in van Braght, Martyrs Mirror; Joseph F. Sohm | PG 65855 |
| smith-consumer | Smith, Wealth of Nations, IV.viii, 1776 | PG 3300 |
| spectator-coffee | Addison, Spectator no. 10, 12 March 1711 | PG 9334 |
| beccaria-torture | Beccaria, On Crimes and Punishments, ch. XII; J. A. Farrer, 1880 | PG 58700 |
| burke-india | Burke, Speech on Mr. Fox's East India Bill, 1 December 1783, Works II | PG 15198 |
| walpole-victories | Walpole to George Montagu, 21 October 1759 | PG 4610 |
| wordsworth-preface | Preface to Lyrical Ballads, 1800 | PG 8905 |
| smiles-self-help | Smiles, Self-Help, 1859, ch. I | PG 935 |
| zola-store | Zola, The Ladies' Paradise, ch. III; E. A. Vizetelly, 1895 | PG 54726 |
| bakunin-science | Bakunin, God and the State, 1882; the English text printed by Mother Earth, translator not named in the file | PG 36568 |
| darwin-bernhardi | Darwin, The Descent of Man, ch. V; Bernhardi, Germany and the Next War, ch. I, A. H. Powles, 1912 | PG 2300, 11352 |
| freud-outrages | Freud, A General Introduction to Psychoanalysis, end of lecture XVIII, 1920 | PG 38219 |
| nietzsche-madman | Nietzsche, The Joyful Wisdom, section 125; Thomas Common, 1910 | PG 52881 |
| dickens-coketown | Dickens, Hard Times, ch. V, 1854 | PG 786 |
| brooke-owen | Brooke, "The Soldier"; Owen, "Dulce et Decorum est" (Poems, 1920) | PG 262, 1034 |
| munitions-women | L. K. Yates, The Woman's Part, 1918 | PG 38437 |
| morgenthau-armenians | Ambassador Morgenthau's Story, 1918, ch. XXIV | PG 55343 |
| jackson-opening | Nuremberg trial, 21 November 1945 (work of the U.S. government) | avalon.law.yale.edu/imt/11-21-45.asp |
| atlantic-charter | Atlantic Charter, 14 August 1941 | avalon.law.yale.edu/wwii/atlantic.asp |

## Pictures

`apeuro-orgaz`, `apeuro-horatii`, `apeuro-saint-lazare`, `apeuro-wanderer`: public domain by the record of Wikimedia Commons
(`content/images/apeuro.json`). Each was looked at 360 points wide before its description was written.

## Tables

| Set | Figures | Read at | Result |
|---|---|---|---|
| slump-table | Change 1929 to 1932: output −23, −24, −41; trade −60, −54, −61; unemployment +129, +214, +232 | W: Great Depression, table from Blum, Cameron and Barnes, 1970 | confirmed |
| drina-towns | Višegrad 63.55 to 9.78, Foča 51.32 to 6.94, Zvornik 59.17 to 33.73, Prijedor 43.85 to 32.48, by district | W: each town, table of ethnic composition | confirmed; whole country 43.48 to 50.11, W: Demographics of Bosnia and Herzegovina |
| women-commons | 19 (1979), 60 (1992), 120 (1997, 101 of them Labour), 263 (2024) | W: Women in the House of Commons; W: 1997 United Kingdom general election; S: for 1979 | confirmed; the size of the House, 635 and 651, on the pages of the elections of 1979 and 1992 |
| greens-votes | 1.5, 5.6, 8.3, 5.1, 7.3 and 6.7 percent; 0, 27, 42, 8, 49 and 47 seats | W: the page of each election | confirmed; 1990 adds the two green lists |

A table of ships sent to Asia by seven countries (Maddison) and one of captives by century (SlaveVoyages) were planned and dropped: no page that
opened gives the figures.

## Claims in the passages written for the app

| Set and claim | Page read | Result |
|---|---|---|
| sugar-and-ships: about 12.5 million put on board, 10.7 million landed | W: Atlantic slave trade | confirmed |
| bernini-square: colonnades four deep, "the maternal arms of Mother Church", Alexander VII | W: St. Peter's Square | confirmed; the page gives odd years for the work, so the passage gives none |
| bernini-square: the pope's protest against the peace of 1648 | W: Peace of Westphalia | confirmed |
| vienna-1683: 14 July to 12 September; Sobieski; Hungary ceded to the Habsburgs | W: Battle of Vienna; W: Treaty of Karlowitz | confirmed |
| two-companies: 4,785 and 2,690 ships, nearly a million people | W: Dutch East India Company | confirmed |
| two-companies, notes: Banda, 1621; Plassey 1757 and the taxes of Bengal, 1765 | W: Dutch conquest of the Banda Islands; W: East India Company | confirmed |
| putting-out: merchants, homes, piecework, outside the guilds | W: Putting-out system | confirmed |
| wesley-fields: 2 April 1739, Bristol; miners of Kingswood (Whitefield had preached to them in February); tickets; the name Methodist | W: John Wesley | confirmed; "a timetable" and "accounts" were cut, not confirmed |
| Calico Acts, 1700 and 1721; Santa Catarina and Grotius; New Laws, 1542 | W: Calico Acts; W: Mare Liberum; W: A Short Account of the Destruction of the Indies | confirmed |
| Beccaria without his name, 1764; admired by Catherine II | W: Cesare Beccaria | confirmed |
| Le Bon Marché and Zola's store; fixed prices | W: Le Bon Marché; W: Au Bonheur des Dames | confirmed |
| uncertain-atoms: Heisenberg 1927; fission, December 1938; Fermi's wife and the racial laws | W: Uncertainty principle; W: Nuclear fission; W: Enrico Fermi | confirmed |
| Armenians: about a million killed; eastern front; Turkish denial | W: Armenian genocide | confirmed (600,000 to 1.5 million) |
| the-troubles: 5 October 1968, August 1969, 30 January 1972 (13 killed at once), 3,532 dead, 1998 | W: The Troubles; W: Bloody Sunday (1972); W: Good Friday Agreement | confirmed |
| welfare-two-views: Beveridge's five giants; the health service free from 1948 | W: Beveridge Report; W: National Health Service | confirmed |
| mitterrand-turn: 39 hours, fifth week, retirement at 60, minimum wage, three devaluations, March 1983, the currency system | W: François Mitterrand; S: trade deficit | confirmed; "German and Japanese" goods became "from abroad". Some historians doubt that 1983 was so sharp a turn |
| ways-out-of-empire: 17 August 1945; the threat to end aid to the Netherlands; American money in Indochina; Suez; seventeen states in 1960 | W: Indonesian National Revolution; W: First Indochina War; W: Suez Crisis; W: Year of Africa | confirmed |
| atlantic-charter: Churchill's statement of 9 September 1941; reaction in West Africa | S: | search summary only |
| creil-scarves: 18 September 1989; law of 15 March 2004 | W: Islamic scarf controversy in France; W: the law | confirmed |
| test-tube-baby: 25 July 1978, 5 lb 12 oz, nine years, the act of 1990 | W: Louise Brown; W: In vitro fertilisation | confirmed |
| pill-and-pope: law of 1920; December 1967; July 1968; the commission's majority | W: Birth control in France; W: Humanae vitae; W: Pontifical Commission on Birth Control; S: for 1920 | confirmed |
| coca-cola-france: finance ministry, Communists, spies; winegrowers | W: Cocacolonization; S: for the winegrowers | confirmed |
| sixty-eight: Nanterre, Sorbonne, no gasoline, "forbidden to forbid", June election | W: May 68; W: Grenelle agreements | confirmed; the workers first rejected the raises, so the passage says "in June" |
| vatican-council: age 76, 1962 to 1965, the Mass, religious freedom, the Jews | W: Second Vatican Council; W: Nostra aetate | confirmed |
| sartre-lecture: October 1945, the crowd, broken chairs, people fainting | S: (Aeon, Publishers Weekly) | search summary only; "women fainted" became "several fainted" |

## The seven claims that dec16-euro.md left open

| Claim | Page read | Result |
|---|---|---|
| France in debt after the Seven Years' War | W: Causes of the French Revolution (1.8 billion livres) | confirmed |
| France liberated after D-Day | W: Liberation of France; W: Liberation of Paris (August 1944) | confirmed |
| Hyperinflation wiped out savings and weakened faith in the Republic | W: Hyperinflation in the Weimar Republic (its effect on the middle class) | confirmed |
| Officeholders under Louis XIV could not be dismissed | W: Paulette (tax); W: Venality | confirmed only that offices could be handed on; the passage and its question now say that |
| West Germany's motive in 1950 | W: Schuman Declaration (Adenauer's welcome); W: European Coal and Steel Community | confirmed in outline |
| Rousseau on girls' education | Émile itself, quoted in the set rousseau-wollstonecraft (PG 5427) | confirmed |
| The Maginot Line outflanked in 1940 | W: Maginot Line; W: Battle of France | confirmed |

## Notes on the wrong answers of the history table (`notes_euro.py`)

990 notes, one for each written wrong answer, took the place of three stock sentences. The rows themselves (dates, descriptions, causes, effects)
stand on `dec16-euro.md`. Of the 280 notes that give a year or a number, 193 were matched by script with the article on their subject (the year
beside the name), and the other 87 were read against the nearest passage: by eye, about half were confirmed there; the rest are common dates that the articles
opened do not give, and nobody has confirmed them. **The notes without a date rest on general knowledge**, so the log enters the rows with the basis `memory` although the rows are sourced.

## Further pages opened for the new sets

Luther on monastic vows (W: Martin Luther); Erasmus's Greek New Testament (W: Erasmus); the Concordat of Bologna, 1516 (W: Concordat of Bologna); the
Navigation Acts from 1651 (W: Navigation Acts); sugar from medicine to the workers' tea (W: History of sugar); the ceiling of the Hall of Mirrors (W: Hall of
Mirrors); the end of judicial torture in Prussia and in Austria, 1776 (W: Frederick the Great; W: Maria Theresa); David's vote for the king's death (W:
Jacques-Louis David); Belgium in 1830 (W: Belgian Revolution); the Congress of Vienna (its own page); free trade in 1906 and insurance in 1911 (W: 1906 United
Kingdom general election; W: Liberal welfare reforms); Bernhardi retired in 1909 (his page); Impressionism named in 1874 (W: Impressionism); the acts of 1918, 1928 and
1970 on votes and pay (W: Representation of the People Act 1918; W: Equal Pay Act 1970); no German bomb (W: German nuclear program during World War II); news of the
camps in 1942 (W: Raczyński's Note); Keynes (W: Keynesian economics); the Basque ETA (W: Basque conflict); lists of women in the Labour Party (W: All-women shortlist); the
National Front from 1972 (W: National Rally).

From general knowledge only: Bakunin and Marx on the state after a revolution; Courbet's remark about painting angels; the trade in Baltic and Levant goods
named in wrong options; the readings of the four pictures.

The explanations and the 459 notes on wrong options of the 51 sets were read once more as a list on 28 December. Doubtful ones were looked up: coffee
reached the Caribbean in 1720 (W: History of coffee), so a note about 1711 no longer names it; the strikers of 1968 first rejected the raises (W: Grenelle
agreements), so an explanation no longer says that wages ended the strikes; a number of munitions workers was cut, not confirmed. Arab protests against the
statement on the Jews (W: Nostra aetate) and aid shared out roughly by population (W: Marshall Plan) are confirmed. **The other general statements in
these notes rest on general knowledge**, and the log says so for each set.

## Items that the notes of earlier rounds left unchecked

`hist-eu.md`, `v320-hist-eu.md` and `frq-history.md` list common knowledge that nobody had opened a page for. Opened now and confirmed: the Poor Law of
1601 and that of 1834; the Corn Law of 1815; royal intendants; the Dawes and Young Plans and the end of reparations in 1932; the United States and the League; the
Suez Canal, 1869; the Napoleonic Code, 1804, and the husband's authority in it; image breaking of 1566; linear perspective and Brunelleschi; Luther on councils that "have often
erred" (W: Diet of Worms); the bad harvests of 1787 and 1788; the split between Tito and Stalin, 1948 (the Red Army and the Partisans took Belgrade together, so "without the Red Army" was changed to "mainly through his own Partisans"); the Marne, September 1914 (W: World War I); Cellini's autobiography; Aquinas and Aristotle; Engels
in Manchester; the Roman Catechism; the Index of 1559; the Philosophical Transactions, 1665; Austrian and Russian troops in Hungary; the wars of German
unification; the Compromise of 1867; Frederick II as "first servant of the state"; Voltaire in the Bastille; Hindenburg's advisers in January 1933. Not opened: repression at Lyon and in the west by region, the discoveries in physics around 1900 beyond W: Uncertainty principle.
