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
