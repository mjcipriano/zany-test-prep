# v320-hist-eu: 30 more AP European History source sets (27 December 2026)

`tools/content_gen/history_sets_euro2.py`: 30 sets of three questions (8 easy, 12 medium, 10 hard). With the 24 of
`history_sets_euro.py` there are six sets for each of the nine units.

All pages were read on 27 December 2026. "W:" is the English Wikipedia article, read as a page and searched by script for
the claim. "S:" is a search result only: the page itself could not be opened from here.

## Exam format

*AP European History Course and Exam Description, Effective Fall 2026* (V.1), the PDF on apcentral.collegeboard.org, read as text.
Page 237: 55 questions "typically appearing in sets of three to four questions, each with one or more stimuli, including primary
texts, secondary texts, images (artwork, photos, posters, cartoons, etc.), charts, or other quantitative data, and maps", with "at least one set
of paired text-based stimuli". Page 236: each unit 10 to 15%. Page 239: multiple choice assesses skills 1 to 5, not argumentation.
The sample sets (pages 241 to 248) were read for the form of the stems; none of their sources or questions is used.

## Texts

Cut by script from the page named. The stretch of the source that each passage comes from is kept in
`tools/tests/data/eu2_sources.json`, and `test_history_sets_eu2.py` finds every line of the passage there.

| Set | Text, translator, first publication | Page |
|---|---|---|
| machiavelli-hired-arms | The Prince, ch. XII; W. K. Marriott, 1908 | gutenberg.org 1232 |
| montaigne-barbarous | Of Cannibals, 1580; Charles Cotton, 1685 (Hazlitt's edition, 1877) | 3600 |
| knox-first-blast | The First Blast of the Trumpet, 1558 | 9660 |
| la-bruyere-peasants | Characters, "Of Mankind" 128; Henri Van Laun, 1885 | 46633 |
| bill-of-rights | English Bill of Rights, 1689 | avalon.law.yale.edu/17th_century/england.asp |
| harvey-heart | On the Motion of the Heart, dedication, 1628; Robert Willis, 1847 | 67065 |
| fichte-addresses | Addresses to the German Nation, VIII; Louis H. Gray, in The German Classics, vol. V, 1914 | 12888 |
| tocqueville-june-days | Recollections; A. Teixeira de Mattos, 1896 | 37892 |
| factory-two-views | Babbage, On the Economy of Machinery, 1832, sections 65 and 361 | 4238 |
| factory-two-views | Brown, A Memoir of Robert Blincoe, 1828. "[had]" stands for "and" | 59127 |
| chadwick-ages | Chadwick's report, 1842: the figures for Rutland, Manchester and Liverpool, "62 per cent." under five, and "wages are nearly double" | 65090 |
| pankhurst-windows | My Own Story, 1914 | 34856 |
| zola-dreyfus | J'Accuse, 1898; in The Trial of Emile Zola, New York, 1898 | 68561 |
| congo-report | Casement's report and the "Notes" of the Congo government (Brussels, March 12, 1904), British Parliamentary Papers, 1904 | 50573 |
| keynes-treaty | The Economic Consequences of the Peace, 1919, ch. VI | 15776 |
| pact-and-protocol | Treaty and secret protocol of August 23, 1939; U.S. Department of State, Nazi-Soviet Relations, 1948 | avalon, 20th_century/nonagres.asp, addsepro.asp |
| two-blocs-1955 | Warsaw Pact, preamble; U.S. Department of State, American Foreign Policy 1950–1955, 1957 | avalon, 20th_century/warsaw.asp |
| westphalia-map | Treaty of Münster, articles LXIV and LXV. The page names no translator; spelling and style are of about 1700 | avalon, 17th_century/westphal.asp |

Written for the app: terror-debate (two passages with opposite views) and wives-and-wages.

## Pictures

Ten, all from Wikimedia Commons file pages that carry the Public Domain Mark; the ledger is `content/images/apeuro.json`. All are works of 1930
or earlier except the photograph of 1961, which the page gives as a work of the U.S. government (National Archives). The page of the Russian
print has no tag for the United States, only for life plus 70 years; the print is of the 1700s, so its age settles it. The Rubens is cropped to
the middle one of its three panels, and the credit line says so.

| Set | Checked | Page | Result |
|---|---|---|---|
| perugino-keys | 1481–1482, for Sixtus IV; subject from Matthew 16; arches and temple | W: Delivery of the Keys | confirmed |
| matsys-money-changer | 1514, Antwerp; prayer book with Mary and the child | W: The Money Changer and His Wife | confirmed |
| matsys-money-changer | Verse of Leviticus 19:35 on the picture in the 17th century | S: Louvre teaching file | search result only; the exact words are not given |
| two-churches | Rubens 1610–1611, center 462 cm tall, first in St. Walburga's, Antwerp | W: The Elevation of the Cross (Rubens) | confirmed |
| two-churches | Assendelft 1649; altars and statues removed, walls painted white | W: Pieter Jansz. Saenredam | confirmed |
| beard-print | Words of the print (Russian on the Commons page); translation ours | Commons: Raskolnik.jpg | read |
| wright-air-pump | 1768; traveling lecturers used the experiment | W: An Experiment on a Bird in the Air Pump | confirmed |
| three-orders-print | 1789; words read from the picture itself | Commons: Troisordres.jpg | read |
| millet-gleaners | 1857; upper classes disliked it; tied to socialism | W: The Gleaners | confirmed |
| red-wedge | 1919–1920, Lissitzky; imprint of the Western Front's political department read from the picture | W; Commons | confirmed |
| wall-1961 | November 20, 1961, East German workers | Commons page | as the page says |

## Data and maps

| Set | Figures | Page | Result |
|---|---|---|---|
| five-cities | London, Amsterdam, Berlin, Vienna, Seville, 1600, 1700, 1800, all from Jan de Vries, European Urbanization, 1500–1800 (1984), Appendix I | github.com/mdlincoln/europop (CC0), data-raw/europop.csv, a transcription of the appendix | read in the file; the book itself did not open. The first draft used a mixed list on Wikipedia |
| chadwick-ages | as above | gutenberg.org 65090 | read in the report |
| alliances-1914, two-blocs-1955, westphalia-map | `history_maps.py` | docs/fact-checks/v320-images.md | rendered with the app's code and looked at, light and dark. The states of 1648 are now shaded, since a letter on the edge of Brandenburg did not show its scattered lands. Luxembourg was missing in 1914 and has been added |

## Claims

| Claim | Page | Result |
|---|---|---|
| Charles VIII in Italy 1494; wars to 1559 | W: Italian Wars | confirmed |
| Machiavelli's militia, its rout and the fall of the republic; Savonarola's excommunication by Alexander VI | W: Niccolò Machiavelli; W: Girolamo Savonarola | confirmed |
| Luther on the keys: "not given to Peter alone, but to the whole community" | gutenberg.org 34904 | read in the text |
| Antwerp a leading market in the early 1500s | W: Antwerp | confirmed |
| French wars of religion 1562–1598; massacre of 1572 | W: French Wars of Religion | confirmed |
| Persian Letters, 1721 | W: Persian Letters | confirmed |
| Knox, Mary I, Mary of Guise; Elizabeth's offense and refusal of a passport | W: The First Blast of the Trumpet; W: John Knox | confirmed |
| More than 280 burned under Mary I | W: Mary I | confirmed |
| Huguenot writers on resistance | W: Monarchomachs | confirmed |
| Antwerp's cathedral stripped in 1566 and 1581; city retaken 1585 | W: Cathedral of Our Lady (Antwerp); W: Eighty Years' War | confirmed |
| Taille paid by peasants and commoners, nobles exempt | W: Taille; W: Louis XIV | confirmed |
| Russian code of 1649; Swedish peasants in the Riksdag | W: Serfdom in Russia; W: Riksdag of the Estates | confirmed |
| Beard tax from 1698, Western models; Old Believers and beards; St. Petersburg 1703; patriarchate replaced 1721 | W: Beard tax; W: Old Believers; W: Saint Petersburg; W: Holy Synod | confirmed |
| James II's Declaration of Indulgence 1687, standing army | W: James II of England | confirmed |
| Galen's liver, Harvey's sums; capillaries seen in 1661 | W: William Harvey; W: Marcello Malpighi | confirmed |
| First women fellows of the Royal Society, 1945 | W: Royal Society | confirmed |
| London's burials above baptisms until the 1790s; growth by migrants | S: Landers, Medical History; Davenport, Newton and Boulton | search result only |
| 16,594 official death sentences, 2,639 in Paris; 1,366 executed June 10 to July 27, 1794; Law of 22 Prairial June 10; Vendée beaten December 1793; Dumouriez's defection | W: Reign of Terror; W: Law of 22 Prairial; W: War in the Vendée; W: Charles François Dumouriez | confirmed |
| Decrees of August 1789 and the hunting laws | W: Abolition of feudalism in France | confirmed |
| Fichte in occupied Berlin 1807–1808; first Burschenschaft, Jena 1815 | W: Addresses to the German Nation; W: Burschenschaft | confirmed |
| June Days and the National Workshops; Louis-Napoleon elected, then coup | W: June Days uprising | confirmed |
| Proudhon, "property is theft" | W: Pierre-Joseph Proudhon | confirmed |
| Blincoe apprenticed 1799; Brown and Carlile, 1828 | W: Robert Blincoe | confirmed |
| Act of 1833: under nines barred, inspectors | W: Factory Acts | confirmed |
| Chadwick's report and the act of 1848 | W: Edwin Chadwick; W: Local board of health | confirmed |
| Fawcett's objection to militancy | W: Millicent Fawcett | confirmed |
| J'Accuse, January 13, 1898; Esterhazy tried behind closed doors and acquitted; Herzl in Paris | W: J'Accuse...!; W: Ferdinand Walsin Esterhazy; W: Theodor Herzl | confirmed |
| Congo passed to Belgium in 1908; effect of the report; sleeping sickness in Uganda and the Congo from 1896 | W: Casement Report; W: Belgian Congo; W: African trypanosomiasis | confirmed |
| Franco-Russian alliance ratified by January 1894 | W: Franco-Russian Alliance | confirmed |
| 28.4 percent literate in the census of 1897; Socialist Realism official from 1932–1934 | W: Education in the Soviet Union; W: Socialist realism | confirmed |
| Keynes at Paris, his resignation; effect on British opinion and appeasement | W: The Economic Consequences of the Peace | confirmed |
| Protocol denied until 1989; Baltic Way | W: Molotov–Ribbentrop Pact; W: Baltic Way | confirmed |
| 3.5 million, 20 percent, left East Germany by 1961; Kennedy's remark; Hungary's fence from May 1989 | W: Berlin Wall; W: Berlin Crisis of 1961; W: Removal of Hungary's border fence | confirmed |
| Hungary's withdrawal from the pact, November 1, 1956; the pact as an answer to West German rearmament; Bundeswehr November 1955 | W: Hungarian Revolution of 1956; W: Warsaw Pact; W: Bundeswehr | confirmed |
| French law of 1965, pill 1967; West German law of 1977; vote in 1944 | W: Women in France; W: Women in Germany; W: Women's suffrage by country | confirmed |
| Married women's paid work rose in western Europe, 1950 to the 1970s. In France women's overall activity hardly rose before 1968; what grew from the early 1960s was wage work, as farm and family helpers left | S: McKay, A History of Western Society; S: INSEE (Marchand and Minni) and OFCE | search results only; passage and key were cut down to wage work |
| The wall at the Brandenburg Gate was made thicker, November 19 to 21, 1961 | S: chronik-der-mauer.de | search result only. That the photograph shows this place is likely and is not stated |
| Provincial tribunals closed and trials moved to Paris, 1794 | W: Reign of Terror | confirmed |
| 80 percent of Soviet women of working age employed in 1970; women did most housework | S: Seventeen Moments in Soviet History; W: Double burden | search result only for the figures, which are not quoted |
| Brandenburg's African forts sold to the Dutch in 1721 | W: Brandenburger Gold Coast | confirmed |

## Not checked against a page

Common course knowledge in notes and explanations: linear perspective in Florence; the venality of office in France; Luther on councils; the harvest
of 1788; the Poor Laws of 1834 and the settlement rules; the cuts in reparations in 1924 and 1929; the battle of the Marne; repression at Lyon and in the west as the
heaviest of the Terror (Greer's regional figures did not open); Tito's break with Stalin beyond its date; Soviet and Western troops in Berlin.

## Second reading

All 90 questions were read again by their writer as a student sees them. One question that the passage answered by itself was replaced
(congo-report, the first).

## Blind reading

A reader who had not seen the keys agreed on 90 of 90 and wrote down the doubts. Changed after it: the passage, picture text, table or map of
eleven sets, and about thirty stems, keys, wrong options or notes. The main ones: wall-1961 asked what the work of November was for, and
the answer was the reason of August; wives-and-wages rested on a rise in the number of working wives that France hardly shows; the secret protocol now
quotes its Baltic clause; an option in red-wedge named the civil war, the answer to another question.

Left as they are: questions that rest on context more than on the source (matsys, the third; zola, the third; wives-and-wages, the third), since the sample sets
of the course description hold such questions too; Yugoslavia's pact with Greece and Turkey of 1953, which does not make it a member of either side; the edition in which
La Bruyère added the paragraph, which could not be confirmed.
