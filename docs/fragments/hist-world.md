# hist-world: source sets for AP World History

`tools/content_gen/history_sets_world.py`: 24 sets of three questions (6 easy, 10 medium,
8 hard). Units 1 to 9 have 2, 2, 3, 4, 3, 4, 2, 2, 2 sets. Every source comes from or
centers on Africa, Asia, the Middle East, Oceania or the Americas, except the graph of
manufacturing shares, which sets Asia beside Britain and the United States.

## Texts and where they were read

All but the four secondary passages were extracted by script from the Project Gutenberg
copy on GitHub (GITenberg, number given) and checked again as substrings after normalizing
spaces, dashes and quotation marks. Cuts are marked "..."; square brackets are our glosses or a
changed capital. Underscores, footnote numbers and the capitals of "benevolent assimilation" were
dropped.

| Set | Text | Copy | English version first published |
|---|---|---|---|
| inca-resettlement | Cieza de León, Second Part of the Chronicle of Peru, ch. 22, tr. Markham | 48785 | 1883 |
| song-loyalist-prison | Wen Tianxiang, prison poem, tr. H. A. Giles, A History of Chinese Literature | 43711 | 1901 |
| envoy-at-vijayanagara | Abd al-Razzaq, quoted in Sewell, A Forgotten Empire | 3310 | 1900 |
| jahangir-orders | Tuzuk-i-Jahangiri, tr. Rogers, ed. Beveridge | 53674 | 1909 |
| busbecq-ottoman-merit | Busbecq, Travels into Turkey | 65414 | 1744 |
| da-gama-gifts | Journal of the First Voyage, tr. Ravenstein | 46440 | 1898 |
| silver-at-manila | Morga, tr. Blair and Robertson | 7001 | 1907 |
| equiano-traders | Equiano, Interesting Narrative, ch. 1 | 15399 | 1789 |
| bolivar-jamaica | Jamaica letter, in Sherwell, Simón Bolívar | 8928 | 1921 |
| osaka-mill-girls | Gulick, Working Women of Japan | 35511 | 1915 |
| lin-opium-letter | Lin Zexu, in Merwin, Drugging a Nation | 33586 | 1908 |
| waitangi-debate | Rewa and Nene, in Buick, The Treaty of Waitangi | 41800 | 1914 |
| philippines-1899 | McKinley; Aguinaldo, in Blount, The American Occupation of the Philippines | 36542 | 1912 |
| hawaii-king-labor | Kamehameha IV, speech of April 7, 1855 | 26501 | 1861 |
| gandhi-medals | Letter to the viceroy, in Freedom's Battle | 10366 | 1922 |
| presidents-on-asia | Truman, January 7, 1953; Carter, January 1980 | 5050 | US federal |
| aids-relief-2003 | G. W. Bush, January 2003 | 5050 | US federal |

Wanted and not used, because no exact copy could be reached: Ibn Battuta on Mali (Gibb, 1929),
Lee Chew (1903), the General Syrian Congress (1919), Zheng He's inscriptions. WebFetch gave only
summaries of them, so nothing was quoted. Ibn Battuta is reported in a secondary passage instead.

## Claims looked up ("W:" is the English Wikipedia page of that name, December 2026)

| Claim | Page | Result |
|---|---|---|
| Resettlement (mitma) followed conquest and served control | W: Mitma | confirmed |
| Cieza in Peru 1548 to 1550; Part 2 published long after his death | W: Pedro Cieza de León | confirmed |
| Qing banner garrisons in provincial cities, among them Xi'an and Hangzhou | W: Eight Banners | confirmed; "walled quarters" cut |
| Wen Tianxiang refused Kublai's offer; Song ended 1279 | W: Wen Tianxiang | confirmed |
| A prisoner of the 1600s recited the poem daily | Giles, same book | confirmed |
| Timur died before reaching China | W: Timur | confirmed |
| Abd al-Razzaq, envoy of Shah Rukh, 1442 to 1445 | W: Abd al-Razzaq Samarqandi | confirmed |
| Vijayanagara founded 1336, Hindu kings, Muslim soldiers | W: Vijayanagara Empire | confirmed |
| Arabian Sea winds reverse by season | W: Monsoon of South Asia | confirmed |
| Caravans of 1,000 camels, water sent out to meet them | W: Trans-Saharan trade | confirmed |
| Taghaza: salt houses, camel skins, enslaved miners, imported dates and millet | W: Taghaza | confirmed |
| White clothes for Friday prayers in Mali | Macmillan reader page with Gibb's text (summary) | confirmed; a sentence on crowded mosques was cut |
| Mansa Musa's fame, jurists and a poet brought back | W: Mansa Musa; W: Timbuktu | confirmed; "architects" left out (disputed) |
| Caravanserais a day's journey apart | W: Caravanserai | confirmed |
| Jahangir mostly kept Akbar's religious policy; Guru Arjan | W: Jahangir | confirmed |
| Jizya restored by Aurangzeb, 1679 | W: Jizya | confirmed |
| Busbecq's mission; devshirme and its careers | W: Ogier Ghiselin de Busbecq; W: Devshirme | confirmed |
| French offices passed to heirs before 1604 | W: Paulette (tax) | confirmed |
| Examinations open in principle, wealth an advantage | W: Imperial examination | confirmed |
| Iran mostly Sunni in 1501; scholars from Lebanon; Shi'a majority by Abbas I | W: Safavid conversion of Iran to Shia Islam | confirmed |
| Chaldiran: Ottoman guns and Janissaries against cavalry | W: Battle of Chaldiran | confirmed |
| Calicut's Muslim merchants; Portuguese guns and passes | W: Zamorin | confirmed |
| Ming taxes in silver, empire-wide from 1580 | W: Single whip law | confirmed |
| Galleons 1565 to 1815; Potosí's silver and the mita | W: Manila galleon; W: Potosí | confirmed |
| Slave arrivals by region, 1701 to 1800 | National Park Service, African American Heritage and Ethnography (from Eltis 2001) | figures copied from the page's table as WebFetch gave it |
| Saint-Domingue's sugar and coffee; deaths above births; 1791 | W: Saint-Domingue | confirmed |
| Túpac Amaru II, 1780 | W: Rebellion of Túpac Amaru II | confirmed |
| Equiano's birthplace debated | W: Olaudah Equiano | confirmed |
| Maize, tobacco and pineapple are New World crops | W: Columbian exchange | confirmed; the page does not trace them to Africa |
| 1808 abdications; peninsulares; caudillos; Gran Colombia | W: Spanish American wars of independence; W: Gran Colombia | confirmed |
| Bairoch's shares | Macmillan "Snapshot" page (figures); Wikispeedia image page (Bairoch, 1982) | figures from the first, which names no source; another Macmillan page credits a related table to Bairoch 1982 |
| Indian cloth, tariffs and mill goods | W: Economy of India under the British Raj | confirmed |
| Tomioka mill, 1872, sold to Mitsui 1893 | W: Tomioka Silk Mill | confirmed |
| Owen on treatment and profit | W: Robert Owen | confirmed |
| Opium balanced Britain's tea purchases; terms of 1842 | W: History of opium in China; W: Treaty of Nanking; W: Lin Zexu | confirmed |
| Treaty texts, signatures, wars, confiscations | W: Treaty of Waitangi | confirmed |
| Khama in London, 1895; Samori; Yaa Asantewaa | W: Khama III; W: Samori Ture; W: Yaa Asantewaa | confirmed |
| War of 1899 to 1902, at least 200,000 civilian deaths | W: Philippine–American War | confirmed |
| Native Hawaiians about 71,000 in 1853; disease | W: Demographic history of Hawaii; W: Native Hawaiians | confirmed; "smallpox in 1853" cut |
| Contract labor after abolition | W: Coolie | confirmed; it does not mention Hawaii |
| Khilafat alliance; Amritsar and the House of Lords; Salt March | W: Khilafat Movement; W: Jallianwala Bagh massacre; W: Salt March | confirmed, except that the Lords' part rests on Gandhi's letter |
| Bengal 1905 and 1911; sabotage in 1942 | W: Partition of Bengal (1905); W: Quit India Movement | confirmed |
| Chile's exports down 83 percent; Brazil's coffee burned | W: Great Depression in Latin America | confirmed |
| Cárdenas: land, oil, Article 27, gifts of jewelry and chickens | W: Mexican oil expropriation; W: Lázaro Cárdenas | confirmed |
| Associated States still dependent on France in 1953 | W: French Union; W: First Indochina War | confirmed |
| Nonaligned vote on Afghanistan, 56 to 9 with 26 abstaining | W: Non-Aligned Movement | confirmed |
| UN membership, 1945 to 1980; 17 admissions in 1960 | W: Enlargement of the United Nations | confirmed; the UN's own page could not be fetched |
| Seventeen African countries independent in 1960 | W: Year of Africa | confirmed; first draft said "France and Belgium let go of most of their colonies", changed |
| Wheat: 17 million tonnes in 1968, up 5; self-sufficient in cereals 1974 | W: M. S. Swaminathan; W: Green Revolution; W: Green Revolution in India | confirmed; schools used as storehouses cut |
| Aral Sea and cotton | W: Aral Sea | confirmed |
| Generic combination at about $300 against $12,000 | W: Cipla | confirmed |
| 39 companies dropped the South African case, 2001 | BMJ news, PMC1120171 | confirmed |

## Not checked against a page

Familiar course facts used in single notes: the Edict of Nantes, Henry VIII, William of Orange, the
Armada, Tordesillas, 1793, Guadalupe Hidalgo, the Monroe Doctrine, the Zimmermann Telegram, the
New Deal, the Nuremberg Laws, the Luddites and Chartists, Menelik at Adwa, Brazil's abolition in
1888, the unification of Hawaii by 1810, Philippine independence in 1946, the Indian navy mutiny,
Chernobyl, Bhopal, the WTO's date, the oil embargo, and Muhammad Ali's state industry.
That sugar planters in Hawaii first brought in Chinese contract workers in the 1850s rests on the
king's own speech.
