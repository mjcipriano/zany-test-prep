# AP Environmental Science, v3.21: what was checked, and against what

28 December 2026. Helper `apes`. Files: `topics_apes.py`, `topics_apes2.py` (new), `env_gen.py`, `env_data.py`,
`env_figures.py`, `hard_lessons_env.py`, the Environmental Science parts of `hard_science.py` and `frq_science.py`.
Each piece also has its own line in `content/reviews/log/apes.jsonl`. Earlier checks are in `dec16-apes.md`, `hard-sci.md`
and `frq-science.md`; what they settled was not looked up again.

How a claim was checked:

- **CED**: the official course description, *AP Environmental Science Course and Exam Description* (V.1, effective Fall 2026)
  and its list of clarifications, both read in full:
  https://apcentral.collegeboard.org/media/pdf/ap-environmental-science-course-and-exam-description.pdf
- **W**: the text of the English Wikipedia article of that title, opened and searched for the claim.
- **S**: the summary of a web search. The page itself was not opened. epa.gov, noaa.gov and cdc.gov could not be opened here.

## Laws and treaties

The course description names ten. Sixteen questions name one or more of them, and each is asked about at least once.

| Claim | Read | Result |
|---|---|---|
| Clean Air Act: limits set by the EPA; lead taken out of gasoline | CED STB-2.A.4; W: Clean Air Act (United States) | confirmed |
| Clean Water Act: permits for point sources (NPDES) | W: Clean Water Act | confirmed |
| Safe Drinking Water Act: public systems, not private wells or bottled water | W: Safe Drinking Water Act | confirmed |
| RCRA (1976): hazardous waste from cradle to grave | W: Resource Conservation and Recovery Act | confirmed |
| CERCLA, or Superfund (1980): cleanup of old and abandoned sites | W: Superfund | confirmed |
| Delaney Clause (1958): no food additive that causes cancer in people or animals | W: Delaney clause | confirmed |
| Endangered Species Act (1973): listed species, their habitats, federal projects | W: Endangered Species Act of 1973 | confirmed |
| CITES (in force 1975): international trade in listed species | W: CITES | confirmed |
| Montreal Protocol (1987), Kigali amendment (2016) | W: Montreal Protocol; W: Hydrofluorocarbon | confirmed |
| Kyoto Protocol (1997): targets for developed countries only, because of past emissions | W: Kyoto Protocol | confirmed |

## Health

| Claim | Read | Result |
|---|---|---|
| Causes and spread of malaria, cholera, tuberculosis, plague, West Nile, Zika, SARS, MERS, dysentery | CED EIN-3.C.2, EIN-3.D.5 to D.12; W: the article on each | confirmed |
| London, 1854: cholera traced to a well near a cesspit (the question uses an invented district) | W: 1854 Broad Street cholera outbreak | confirmed |
| MERS from camels; SARS traced through civets to bats | W: MERS; W: SARS | confirmed |
| Travelers should avoid mosquito bites for 3 weeks after a trip to a Zika area | S: CDC, Preventing Zika | confirmed by summary |
| More than 80% of mesothelioma follows exposure to asbestos | CED EIN-3.C.3; W: Mesothelioma | confirmed |
| Methylmercury is held in muscle protein, not in fat | S: EPA fact sheet of 2001; a study written with the USGS | **changed**: `ef_biomagnification` said that every toxin it names is stored in fat; the lesson card said the same of toxins in general |
| Male fish that make egg-yolk protein are a sign of estrogens in water | W: Vitellogenin | confirmed; the river and its numbers are invented |

## Energy

| Claim | Read | Result |
|---|---|---|
| Three Mile Island (1979, stuck valve), Chernobyl (1986, during a test), Fukushima (2011, earthquake, then tsunami over the backup generators) | W: the article on each | confirmed |
| Cesium-137: half-life about 30 years | `dec16-apes.md` | confirmed there |
| About 80% of the world's energy is from fossil fuels | W: World energy supply and consumption (2022) | confirmed |
| Coal gives off the most CO₂ per kilowatt-hour | EIA 2023, in `dec16-apes.md`: petroleum 2.46 lb/kWh, coal 2.31, gas 0.96 | **changed**: the row on coal now compares it with oil and gas per unit of energy |
| Lignite holds less heat per kilogram, and gives off more CO₂ for the heat, than harder coal | CED ENG-3.C.3; W: Lignite | confirmed; 8, 15, 27 and 30 MJ/kg are typical values |
| Oil sands take more energy per barrel | CED ENG-3.C.5; W: Oil sands | confirmed |
| Japan imports most of its fuel | W: Energy in Japan | confirmed |
| Lithium is won from brines of salt lakes | W: Lithium | confirmed |
| Power in wind goes with the cube of its speed; tides can be predicted; most hydrogen comes from natural gas | W: Wind power; W: Tidal power; W: Hydrogen production | confirmed |
| Geothermal plants can release hydrogen sulfide | S: EIA; Union of Concerned Scientists | confirmed by summary |
| Recycled aluminum takes 5% of the energy | W: Aluminium recycling | confirmed |

## Earth, climate and air

| Claim | Read | Result |
|---|---|---|
| Tilt of the axis 22.1° to 24.5°; a larger tilt makes seasons stronger | W: Axial tilt; W: Milankovitch cycles | confirmed |
| Earth is closest to the sun in early January | W: Apsis (Earth) | confirmed |
| Noon sun and length of day at 0°, 30° and 60° | worked out in code from the tilt of 23.5° | — |
| Sea level about 125 m lower 20,000 years ago | W: Last Glacial Maximum | confirmed; the points between are rounded |
| Ice cores: CO₂ about 180 ppm in ice ages, 280 before industry, over 420 now | W: Ice core; W: Carbon dioxide in the atmosphere of Earth | confirmed |
| Loam is about 40% sand, 40% silt, 20% clay | W: Loam | confirmed |
| Lead in the air fell by 99% from 1980 to 2018 | S: EPA, Lead in Air | confirmed by summary; the city in the table is invented |
| CFC-12: 10,900; HFC-134a: 1,430; HFCs do not harm ozone | S: EPA, GWP reference table | confirmed by summary |
| Cars have had catalytic converters since 1975 | W: Catalytic converter | confirmed |

## Life, land and waste

| Claim | Read | Result |
|---|---|---|
| United States, 2018: 292.4 million tons of trash; 69 recycled, 25 composted, 146 buried | S: EPA, national overview | confirmed by summary; "burned for energy, or other" is the rest, 52 |
| Cereal harvest for each person has risen since 1961 | S: Our World in Data; FAO | confirmed by summary |
| Grass on copper mines has evolved a tolerance of copper | S: McNeilly and Bradshaw (1968) | confirmed by summary |
| PCBs in the Arctic | CED STB-3.H.3; W: Persistent organic pollutant | **changed**: a question said that PCBs were never used in the high Arctic, which no page says; it now speaks of places where nobody used them |
| Oil on feathers lets in the cold | S: NOAA | confirmed by summary |
| Tires hold water in which mosquitoes breed | W: Tire recycling | confirmed |
| Zebra mussels: filter feeders, over 1 million eggs a year | W: Zebra mussel | confirmed |
| Bald eagle: DDT, off the list in 2007 | W: Bald eagle | confirmed |
| Desert tortoises live 70 to 80 years; soil crusts can take decades or longer to recover | W: Desert tortoise; W: Biological soil crust | confirmed |
| Mayfly young need clean water with much oxygen; cheetahs are alike genetically; dams and salmon on the Columbia | W: Mayfly; W: Cheetah; W: Columbia River | confirmed |
| Most oxygen that fresh water holds: 11.3, 9.1 and 7.6 mg/L at 10, 20 and 30°C | worked out by the formula of Benson and Krause (11.29, 9.09, 7.56) | the table of the USGS was not opened |

## The 156 terms

Every definition was compared with its Wikipedia article and with the course description. They agree. The named facts in the
situations were checked here or in `dec16-apes.md`, among them North Atlantic right whales (about 380), the Javan
rhinoceros (about 74), the San Andreas Fault, the Andes and the Himalayas, coal in Wyoming, heating in Iceland, and
kudzu.

## Not confirmed

- Methane at 1,650 ppb in the mid-1980s (`ev_percent`) is from memory. The NOAA table could not be opened, and a search did
  not give the figure.
- The 2 ppm of DDT in fish (biomagnification) is the usual textbook figure. No page was found.
- Efficiencies of machines, kilograms of grain for each kilogram of meat, and the like are round figures given in the question.
- Passages, towns, lakes, farms and their data are invented for the app. Nothing was taken from a released exam.
- No figure was seen in the app's own renderer.

## Blind reading, 29 December 2026 (blind-b)

256 questions of 144 sets and 18 draws of the three computed types answered without the keys: all agreed. The statements of the course description and
of the encyclopedia pages that the log quotes were found on the pages. Changed after it:

| Where | Fault | Now |
|---|---|---|
| `light-in-a-lake` | Red light 32% at 1 m and 1% at 5 m: no single law of absorption gives both | 35 and 1; blue 93, 69, 48, 11 (each meter lets the same share through) |
| `the-shrinking-marsh` | 2.5 ducks a hectare throughout, and a steady population in 2010 with 3.0 young a pair, against 5.0 in 1980 | the young recover to 4.9 once the ducks fit the marsh; the question names 1980 to 2000 |
| `no-tilt` | "Every place on Earth would have the same climate all year" can be read as the key | "The equator and the poles would have the same climate" |
| `why-species-vanish` | The caption answered the second question; "forests" for all loss of habitat | caption cut; "wild land" |
| `from-peat-to-hard-coal` | 8 MJ/kg for peat "as it comes from the ground": W: Heat of combustion gives 6 damp and 15 dry | fuel "as a power plant receives it"; lignite 15 and anthracite 29 MJ/kg as received (W: Lignite, Anthracite) |
| Fourteen questions | Wrong answers that nobody would choose ("insects grow too large", "turned into fresh water") | common mistakes, each with its note |

Not opened, only the summary of a web search: lead in the air down 99% from 1980 to 2018 (EPA); trash in 2018 (EPA: 292.4 million tons, 69.0 recycled, 24.9
composted, 146.1 buried); CFC-12 10,900 over 100 years (EPA; W: Global warming potential has the newer 10,200); cloth masks and smoke (EPA, NIOSH). The hosts
are closed to this session. Now read on a page: food for each person since 1961 (W: Food security), three weeks without bites after a Zika trip (W: Zika fever),
copper and grass on old mines (W: Parapatric speciation), oil and feathers (W: Oil spill).
