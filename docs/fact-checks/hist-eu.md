# hist-eu: AP European History source sets (22 December 2026)

`tools/content_gen/history_sets_euro.py`: 24 sets of three questions (6 easy, 10 medium, 8 hard).

## Where the texts were read

All were extracted by script from Project Gutenberg texts (GITenberg mirror on GitHub, file number below) and
each stretch between cuts was found again in the file after normalizing spaces, dashes, italics marks and quotes.
None was typed from memory or read through a summarizing reader.

| Set | Text, translator, first publication | File |
|---|---|---|
| more-sheep | More, Utopia; Gilbert Burnet, 1684 | 2130 |
| vasari-properzia | Vasari, Lives, vol. V; Gaston du C. de Vere, 1913 | 28421 |
| luther-teresa | Luther, Open Letter, in Works vol. II; C. M. Jacobs, 1915 | 34904 |
| luther-teresa | Teresa, Life, ch. XXV; David Lewis, 1870 (third edition, 1904, read) | 8120 |
| veronese-inquisition | Crawford, Salve Venetia, vol. II, 1905 | 67156 |
| scot-witches | Scot, The Discoverie of Witchcraft, 1584 (1886 reprint) | 60766 |
| saint-simon-court | Saint-Simon, Memoirs; Bayle St. John, 1857 | 3875 |
| galileo-messenger | Galileo, The Sidereal Messenger; E. S. Carlos, 1880 | 46036 |
| montagu-smallpox | Montagu, Letters, 1763, letter XXXI | 17520 |
| rousseau-wollstonecraft | Rousseau, Emile; Barbara Foxley, 1911 | 5427 |
| rousseau-wollstonecraft | Wollstonecraft, Vindication, 1792 | 3420 |
| equiano-commerce | Equiano, Interesting Narrative, 1789 | 15399 |
| burke-paine | Burke, Reflections, 1790, in Works vol. III | 15679 |
| burke-paine | Paine, Rights of Man, 1791 | 3742 |
| police-letter-stael | Staël, Ten Years' Exile, English translation, 1821 (translator not named) | 16245 |
| maternity-letters | Women's Co-operative Guild, Maternity, 1915, letter 26 | 50077 |
| kandinsky-insecurity | Kandinsky; M. T. H. Sadler, 1914 | 5321 |
| gandhi-home-rule | Gandhi, Indian Home Rule, his own English; fifth edition, Madras, 1922, read | 40461 |
| goldman-russia | Goldman, My Further Disillusionment in Russia, 1924 | 74192 |
| truman-1951 | Truman, State of the Union, January 8, 1951 (work of the U.S. government) | 5039 |

Four passages were written for the app: bread-and-silver, dutch-pictures, greek-revolt, guest-workers.

## Data

| Set | Figures | Read at | Result |
|---|---|---|---|
| ireland-census | 1821 to 1901: 6.8, 7.77, 8.18, 6.55, 5.8, 5.4, 5.18, 4.7, 4.46 million, shown to one decimal | W: Irish population analysis | confirmed |
| weimar-votes | Reichstag votes 1928, 1930, July 1932, rounded to whole percent; "Liberals" is DDP/State Party plus DVP | W: the page of each election | confirmed; sums in the notes are of the rounded figures |
| births-falling | Total fertility, France, Italy, Poland, 1960 to 2000 | FRED tables of World Bank data (SPDYNTFRTINFRA, -ITA, -POL) | confirmed |

## Claims checked ("W:" is the English Wikipedia article)

| Claim | Page read | Result |
|---|---|---|
| Enclosure for sheep; Tudor laws against it; private acts usual from the 1750s; about a fifth of England | W: Enclosure | confirmed |
| Properzia de' Rossi worked on San Petronio in the 1520s | W: Properzia de' Rossi | confirmed |
| Prices rose about 1520 to 1640, grain first; Bodin 1568; population as well as silver | W: Price revolution | confirmed |
| Second serfdom: grain exports, weak towns, rulers dependent on nobles | W: Second serfdom | confirmed (as Blum's explanation) |
| Dutch grain trade from the Baltic, the "mother trade" | W: Economic history of the Netherlands (1500-1815) | confirmed |
| English traveler of 1640 on blacksmiths and cobblers owning pictures | W: Dutch Golden Age painting | confirmed; "by the forge" and the traveler's name cut, not confirmed |
| Vermeer, Hals and Rembrandt died poor; no church market | same | confirmed |
| Teresa's Life denounced to and examined by the Inquisition | introduction to file 8120 | confirmed |
| Veronese told to change the picture; renamed it, kept the figures | W: The Feast in the House of Levi | confirmed |
| Trent's decree on images, 1563, stressed teaching | W: Council of Trent | confirmed |
| Scot wrote to stop the prosecution of poor and aged people | W: The Discoverie of Witchcraft | confirmed |
| Charges followed refused charity | LEMDO, Witchcraft Accusations | page gives it as Macfarlane's hypothesis; worded "some historians argue"; the guilt of the refuser cut |
| Trials fell as courts doubted proof and torture | W: Witch trials in the early modern period | confirmed in outline |
| Saint-Simon's rank, years at court, resentment; memoirs written later | W: Louis de Rouvroy, duc de Saint-Simon | confirmed |
| Louis XIV, the Fronde, nobles at Versailles, noble tax exemption | W: Louis XIV | confirmed |
| Le Brun painted the king's victories in the Hall of Mirrors | W: Hall of Mirrors | confirmed; a line on Apollo cut |
| Galileo's dedication and his post with the Medici | W: Sidereus Nuncius | confirmed |
| Montagu's letter dated April 1, 1717 | W: Mary Wortley Montagu; file 17520 | confirmed |
| Cholera reached Europe about 1830 | W: 1826-1837 cholera pandemic | confirmed |
| Talleyrand's report offered women a domestic education; Vindication dedicated to him | W: A Vindication of the Rights of Woman | confirmed |
| Women's clubs banned October 1793 | W: Society of Revolutionary Republican Women | confirmed |
| Salon hostesses chose guests and topics | W: Salon (gathering) | confirmed (historians differ on their weight) |
| French Academy: elected for life, first woman 1980 | W: Académie française | confirmed |
| Equiano: 1789, abolitionist in London | W: Olaudah Equiano | confirmed |
| Navigation Acts repealed 1849 | W: Navigation Acts | confirmed |
| Burke on 1688 and 1789; for Catholic relief; doubtful of democracy | W: Edmund Burke; W: Reflections on the Revolution in France | confirmed |
| On Germany: 10,000 copies destroyed, author exiled, 1810 | W: Germaine de Staël; file 16245 | confirmed |
| Famine deaths about a million, a million or more left; later marriage | W: Great Famine (Ireland) | confirmed |
| Greek revolt: 1821, Byron 1824, Navarino October 1827, independence 1830; motives of the powers | W: Greek War of Independence; W: Battle of Navarino; W: Congress of Laibach | confirmed |
| Massacre at Chios shown in 1824 | W: The Massacre at Chios | confirmed |
| Naples ended by Austria, Spain by France | W: Revolutions of 1820 | confirmed |
| National Insurance Act 1911, German precedent of 1883, Guild pressure for the benefit | W: National Insurance Act 1911; W: Women's Co-operative Guild | confirmed |
| Kandinsky's book, 1911, and early abstract works | W: Concerning the Spiritual in Art | confirmed |
| Comte and positivism | W: Positivism | confirmed |
| Gandhi wrote in Gujarati, 1909, own translation, against violence | W: Hind Swaraj or Indian Home Rule | confirmed; no year given for the English text, so none is stated |
| Mughal decline after 1707; rivalry with the French; crown rule 1858 | W: East India Company | confirmed |
| Goldman deported 1919, in Russia 1920 and 1921, first welcomed the Revolution | W: Emma Goldman | confirmed |
| Kronstadt demands and suppression, March 1921 | W: Kronstadt rebellion | confirmed |
| Constituent Assembly dissolved January 1918; What Is to Be Done? 1902 | W: Russian Constituent Assembly; W: What Is to Be Done? | confirmed |
| Ruhr occupied 1923 to 1925; "social fascism" line | W: Occupation of the Ruhr; W: Social fascism | confirmed |
| Marshall Plan from 1948; Poland and Czechoslovakia made to withdraw; Comecon 1949 | W: Marshall Plan; W: Comecon | confirmed |
| Recruitment treaties 1955, 1960, 1961; stop in 1973; families came after | W: Gastarbeiter; W: Turks in Germany | confirmed |
| Windrush 1948; Commonwealth citizens' right of entry before 1962 | W: HMT Empire Windrush; W: Commonwealth Immigrants Act 1962 | confirmed |
| Causes and effects of low fertility | W: Sub-replacement fertility | confirmed; the page doubts that contraception explains recent trends, so it is one cause among others here |
| Poland's fall in births after 1990 tied to the labor market and family policy | Kotowska et al., Demographic Research 19 (2008), abstract | confirmed as the study's emphasis |
| Martial law in Poland, December 1981 to July 1983 | W: Martial law in Poland | confirmed |

## Not checked against a page

Standard course knowledge used in explanations and notes of wrong options: the Poor Law of 1601, the Corn Laws of
1815, royal intendants, the Dawes Plan and the American stance on the League and war debts, the Suez Canal (1869),
the Napoleonic Code (1804), the discoveries in physics around 1900, image breaking in the Low Countries.

## Blind reading (22 December 2026)

All 72 questions were answered from the sheet by a reader who had not seen the keys: 72 of 72 agree. The doubts led to
these changes. The number of questions is the same, and no key changed.

| Set | Change |
|---|---|
| bread-and-silver | Four wrong options that gave themselves away replaced (rye through the Alps, a Peru to Danzig fleet, pepper and German ports, a church ban on serfdom); one note claimed more than the passage says |
| vasari-properzia | "Because she was a woman" left the test piece defensible as a second answer; the question now asks for a limit that a man of equal skill would not have met |
| luther-teresa | The question now asks where "these two passages" disagree, since faith and works is the better-known quarrel |
| veronese-inquisition | An option in the third question named the Council of Trent and its concern with images, the answer to the first; replaced |
| ireland-census | An option in the second question named the potato blight, the answer to the first; replaced, with the option on a two-child law |
| gandhi-home-rule | The Ottomans in northern India replaced by the Marathas |
| truman-1951 | Two options that the source line or the text refuted at a glance replaced |
| guest-workers | An option contradicted its own question ("in the same decades", "after the end of the Cold War"); replaced. "A Turk" is now "a Turkish worker" |

Pages read for the changes (through WebFetch, which summarizes; no quotation rests on it):

| Claim | Page | Result |
|---|---|---|
| Inquisition in Venice abolished in 1797; three lay members named by the state | W: Venetian Holy Inquisition | confirmed |
| Veronese ordered to change the picture; title changed, inscription added | W: The Feast in the House of Levi | confirmed |
| Land War from 1879; rent strikes and boycotts | W: Land War | confirmed |
| Plantations with English and Scottish settlers, 1550s to the 1600s | W: Plantations of Ireland | confirmed |
| Marathas: great power, not all of India, rival chiefs | Wikiwand copy of W: Maratha Empire | confirmed |
| French agreements with Italy (1946) and Spain (1963) | bpb.de, country profile France | confirmed |
| London Transport in Barbados from 1956, with the government's help | ltmuseum.co.uk | confirmed |
| The Dutch carried most Baltic grain | W: Baltic maritime trade | confirmed; the page is silent on Venice, Spain and Portugal, whose notes rest on course knowledge |

The new options have not had a blind reading of their own. Not changed: three of the four passages written for the app end on a
balanced closing line, and the last lines of greek-revolt nearly state the answer to its first question.
