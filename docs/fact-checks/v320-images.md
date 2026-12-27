# Fact checks: maps of the past and picture sources (v3.20)

Read on 27 December 2026 unless a line says otherwise. Maps: `tools/content_gen/history_maps.py`, outlines
`tools/make_history_outlines.py`.

## Sources of the outlines

| Source | Licence, read where | Used for |
|---|---|---|
| Cliopatria, Seshat Global History Databank, commit 04b4e06 of 24 November 2026 | CC BY 4.0: LICENSE.md of github.com/Seshat-Global-History-Databank/cliopatria ("give appropriate credit ... provide a link to the Creative Commons license, and indicate if changes were made") | borders |
| Natural Earth 1:50m land, github.com/nvkelso/natural-earth-vector, commit ca96624 | Public domain: LICENSE.md ("No permission is needed to use Natural Earth") | coasts |

Cliopatria's README says that its maps "reflect only one version of the territory held by past polities" and that users are
"solely responsible for assessing its suitability". So each map was checked in three ways:

1. The borders were laid over today's (Natural Earth 1:50m countries). Where a border of the time is known to be a border of today
   (Spain and Portugal, France and Spain, Bohemia, most of Africa), the two agree to about a tenth of a degree, less than a pixel.
2. A list of cities and the state that held each, written apart from the outlines, is tested against the finished map
   (`tools/tests/test_history_maps.py`, `CITIES`).
3. The faults found were corrected, or the border is listed below as approximate: **no question may turn on it**.

## Europe in 1815

Checked against Wikipedia, "Congress of Vienna" (the Final Act).

- Found and corrected: the file draws Prussia in 1815 under the name "German Confederation", with Hanover inside it. The
  German states are taken from its year 1840, when Prussia is drawn without Hanover; their borders did not change between 1815
  and 1866, but for small places (Lichtenberg, 1834). Tuscany is drawn as Austrian; it is put with the Italian duchies. The file still lists a Grand Duchy of Berg.
- Agrees with the article: Prussia has three-fifths of Saxony, Posen, Danzig and the Rhineland; Russia has most of the Duchy of Warsaw and keeps
  Finland; Austria has Lombardy and Venetia, Tyrol, Salzburg, the Illyrian provinces and Tarnopol; the Netherlands and Belgium are one kingdom; Sardinia has Genoa.
- Drawn together: Serbia, Wallachia and Moldavia (self-governing under the sultan) with the Ottoman Empire; Luxembourg with the
  Netherlands (personal union); Neuchâtel with Switzerland (a canton whose prince was the king of Prussia); Schleswig and Holstein with Denmark; Lucca and Tuscany, Parma and Modena as "Italian duchies".
- Not shown: the outline of the German Confederation, Kraków (a free city), Malta, the Ionian Islands (British), San Marino.
- Approximate: borders between the smaller German states (drawn as one group, with no lines inside).

## Africa in 1914

Checked against Wikipedia, "Scramble for Africa" (list of colonies by power) and today's borders: for 45 states of today, the power
that covers at least nine-tenths of the state on the map is the one in the list; the others are explained here.

- Found and corrected: the file gives Britain the east of Libya as far west as 19° E; Belgium a strip west of the Congo and
  Ubangi rivers (French); Italy the land west of the Juba River, which was British until 1925 (Wikipedia, "Jubaland": "In
  1925, Jubaland was ceded to Italy"). It names Nigeria and Gambia "British Gold Coast".
- Right, though different from today: Cameroon with the land France ceded in 1911 (Wikipedia, "Neukamerun"); German East Africa with
  Rwanda and Burundi; Togo with a strip that is now in Ghana; the Sarra triangle south of 22° N counted with the Sudan until 1934
  (Wikipedia, "Sarra Triangle").
- Counted as British: Egypt (occupied from 1882, a protectorate only from December 1914) and the Sudan (ruled jointly with Egypt in name).
- Approximate: Libya's borders with Egypt (Wikipedia, "Egypt–Libya border": the treaty of 6 December 1925 "finalised the border at its current
  position") and with French territory in the west ("Algeria–Libya border").
- Not shown: Tangier, Ifni, Walvis Bay and the small islands.

## The Mongol khanates, about 1300

The writers asked for about 1280. The file draws the four realms apart only from 1294 (the death of Khubilai), so the map is dated "about 1300".
Checked against Wikipedia, "Ilkhanate", "Golden Horde", "Chagatai Khanate", "Yuan dynasty", "Division of the Mongol Empire".

- Agrees: the Ilkhanate covers Iran, Azerbaijan, Turkey, Iraq, Armenia, Georgia and parts of Afghanistan and Pakistan; the Golden
  Horde runs from the Danube to Siberia, with the Black Sea, the Caucasus and the Caspian to its south; the Chagatai Khanate from the Amu Darya to the Altai; the Yuan
  has China, Mongolia and Tibet.
- Drawn together: Korea (Goryeo), a vassal kingdom whose status the article calls "unclear", with the Yuan (the description says so);
  the Seljuks of Rum with the Ilkhanate.
- The Russian principalities paid tribute to the Golden Horde and are not drawn as part of it. The northern edge there is approximate: Moscow lies on the line.
- Approximate: every border in Siberia, and that between the Chagatai Khanate and the Yuan, which was fought over (the Chagatai article describes Kaidu's wars).

## Empires of Eurasia, about 1700

Checked against Wikipedia, "Mughal Empire" ("The empire at its greatest extent c. 1700, under Aurangzeb"), "Treaty of Karlowitz", "Treaty of
Zuhab", "Treaty of Nerchinsk", "Qing dynasty".

- Agrees: the Ottomans hold Mesopotamia with Baghdad (1639) and have lost Hungary and Croatia (1699); the Safavids hold eastern Armenia and
  Georgia; the Qing hold Taiwan (1683) and Outer Mongolia (the wars against Galdan), but not yet Dzungaria or Tibet; Russia reaches the Pacific and its
  border with the Qing runs north of the Amur (1689).
- Drawn together: the Crimean Khanate, Wallachia and Moldavia with the Ottoman Empire, as vassals.
- "Russia", not "Russian Empire": the tsar took the title of emperor in 1721.
- Approximate: the desert borders of Arabia and Egypt, the southern tip of India (the Mughals were at war with the Marathas there), the edge of Russian
  Siberia toward the Kazakh steppe, Azov (ceded to Russia from 1700 to 1711).
- The map of three empires about 1600 was not made: this one shows the same three, with borders set by treaties.

## Europe about 1550

Checked against Wikipedia, "Charles V, Holy Roman Emperor" (his inheritance: Spain, Naples, Sicily, Sardinia, the Low Countries, Franche-Comté), "Duchy of Prussia" (a
fief of the Polish crown).

- Found and corrected: the file joins Austria, Bohemia and Royal Hungary to Spain and calls the Netherlands and Franche-Comté "Habsburg Monarchy"; they are
  sorted here into Charles V's Spanish and Burgundian lands ("Spain and its lands") and those his brother Ferdinand governed ("Austrian Habsburg lands"). Charles
  was emperor over the whole Empire: a question must not say that the unshaded German states were outside it. The Genoese coast, drawn as
  Spanish, is put with the Italian states; Utrecht, drawn as an imperial state, with the Netherlands.
- Drawn together: Milan and Naples with Spain; Transylvania, Wallachia, Moldavia and the Crimea with the Ottoman Empire, as vassals; Savoy and Piedmont with
  France, which occupied them from 1536 to 1559; Trent with Austria; all Ireland as one area, though the English crown ruled only part of it.
- Not shown: the outline of the Holy Roman Empire, Calais, Ragusa, Malta, the borders between German states.
- Approximate: Livonia's and Russia's borders, the Ottoman border in Hungary.

## Europe after the Peace of Westphalia, 1648

Borders of 1650. Checked against Wikipedia, "Peace of Westphalia": Sweden has Western Pomerania, Wismar, Bremen and Verden; Brandenburg-Prussia has Farther Pomerania, Halberstadt and
Minden; France has Metz, Toul, Verdun and the towns of Alsace; the Dutch Republic and Switzerland are independent.

- Found and corrected: Catalonia, which French armies held from 1641 until Spain retook Barcelona in 1652 (Wikipedia, "Reapers' War"), and Roussillon are drawn as Spanish.
  The file has no state in the north of Scotland; it is put with the rest. Its name "Commonwealth of England" (from 1649) is not used: the map says "British kingdoms".
- Approximate: Alsace and Lorraine (a patchwork), Magdeburg (promised to Brandenburg in 1648), the borders of the southern steppe.
- Not shown: the outline of the Holy Roman Empire.

## Europe in the summer of 1914

Checked against Wikipedia, "Triple Alliance (1882)", "Triple Entente", "Treaty of Bucharest (1913)", and today's borders where they have not moved.

- Agrees: Alsace-Lorraine, Posen and northern Schleswig are German; Trent, Trieste, Galicia and Bosnia Austro-Hungarian; Finland, Poland and Bessarabia Russian; after the Balkan
  Wars Serbia has Skopje, Greece has Salonika, Bulgaria reaches the Aegean and the Ottomans keep Edirne.
- `ALLIANCES_1914` shades the alliances as they stood before the war: Italy belonged to the Triple Alliance and did not join its war in 1914.
- Luxembourg, neutral and occupied by Germany on 2 August 1914, has its own small outline (drawn with Belgium until the blind reading missed it); Crete with Greece; Cyprus lies outside the frame.

## Europe in 1955

Checked against Wikipedia, "Member states of NATO" (twelve founders; Greece and Turkey 1952; West Germany 1955) and "Warsaw Pact" (signed 14 May 1955
by Albania, Bulgaria, Czechoslovakia, East Germany, Hungary, Poland, Romania and the Soviet Union). The membership is typed a second time in the test.

- The Saar, under French protection until the end of 1956, is drawn with France, as it was in 1955 (Wikipedia, "Saar Protectorate").
- West Berlin is too small to show. The United States, Canada and Iceland, members of NATO, lie outside the frame.
- Spain joined NATO only in 1982; Yugoslavia was communist and in neither alliance.
