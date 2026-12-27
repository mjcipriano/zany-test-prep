"""The elements for the periodic table of the reference sheets.

One line each: atomic number, symbol, name, period, group (``-`` for the two rows set
apart under the table), standard atomic mass (``-`` where there is none, because the
element has no stable or long-lived form with a fixed natural mix).

Masses: IUPAC Commission on Isotopic Abundances and Atomic Weights, standard atomic
weights 2021 (abridged value where the standard one is a range), rounded to two places,
hydrogen to three and lead to one. Read from the tables of two Python packages,
``periodictable`` 2.1.0 (which quotes ciaaw.org) and ``mendeleev`` 1.4.0; the two agree
on every element. The 2024 revisions (Gd, Lu, Zr) do not change the second decimal place.

All 118 were compared with the table students get (AP Chemistry Course and Exam Description,
Appendix 1). It prints Mg 24.30 (IUPAC 24.305) and Eu 151.97 (IUPAC 151.964); those two are given
here as printed there, so that a sum worked with this table comes out as it does on the exam.
"""
ELEMENTS = """
1 H Hydrogen 1 1 1.008
2 He Helium 1 18 4.00
3 Li Lithium 2 1 6.94
4 Be Beryllium 2 2 9.01
5 B Boron 2 13 10.81
6 C Carbon 2 14 12.01
7 N Nitrogen 2 15 14.01
8 O Oxygen 2 16 16.00
9 F Fluorine 2 17 19.00
10 Ne Neon 2 18 20.18
11 Na Sodium 3 1 22.99
12 Mg Magnesium 3 2 24.30
13 Al Aluminum 3 13 26.98
14 Si Silicon 3 14 28.09
15 P Phosphorus 3 15 30.97
16 S Sulfur 3 16 32.06
17 Cl Chlorine 3 17 35.45
18 Ar Argon 3 18 39.95
19 K Potassium 4 1 39.10
20 Ca Calcium 4 2 40.08
21 Sc Scandium 4 3 44.96
22 Ti Titanium 4 4 47.87
23 V Vanadium 4 5 50.94
24 Cr Chromium 4 6 52.00
25 Mn Manganese 4 7 54.94
26 Fe Iron 4 8 55.85
27 Co Cobalt 4 9 58.93
28 Ni Nickel 4 10 58.69
29 Cu Copper 4 11 63.55
30 Zn Zinc 4 12 65.38
31 Ga Gallium 4 13 69.72
32 Ge Germanium 4 14 72.63
33 As Arsenic 4 15 74.92
34 Se Selenium 4 16 78.97
35 Br Bromine 4 17 79.90
36 Kr Krypton 4 18 83.80
37 Rb Rubidium 5 1 85.47
38 Sr Strontium 5 2 87.62
39 Y Yttrium 5 3 88.91
40 Zr Zirconium 5 4 91.22
41 Nb Niobium 5 5 92.91
42 Mo Molybdenum 5 6 95.95
43 Tc Technetium 5 7 -
44 Ru Ruthenium 5 8 101.07
45 Rh Rhodium 5 9 102.91
46 Pd Palladium 5 10 106.42
47 Ag Silver 5 11 107.87
48 Cd Cadmium 5 12 112.41
49 In Indium 5 13 114.82
50 Sn Tin 5 14 118.71
51 Sb Antimony 5 15 121.76
52 Te Tellurium 5 16 127.60
53 I Iodine 5 17 126.90
54 Xe Xenon 5 18 131.29
55 Cs Cesium 6 1 132.91
56 Ba Barium 6 2 137.33
57 La Lanthanum 6 3 138.91
58 Ce Cerium 6 - 140.12
59 Pr Praseodymium 6 - 140.91
60 Nd Neodymium 6 - 144.24
61 Pm Promethium 6 - -
62 Sm Samarium 6 - 150.36
63 Eu Europium 6 - 151.97
64 Gd Gadolinium 6 - 157.25
65 Tb Terbium 6 - 158.93
66 Dy Dysprosium 6 - 162.50
67 Ho Holmium 6 - 164.93
68 Er Erbium 6 - 167.26
69 Tm Thulium 6 - 168.93
70 Yb Ytterbium 6 - 173.05
71 Lu Lutetium 6 - 174.97
72 Hf Hafnium 6 4 178.49
73 Ta Tantalum 6 5 180.95
74 W Tungsten 6 6 183.84
75 Re Rhenium 6 7 186.21
76 Os Osmium 6 8 190.23
77 Ir Iridium 6 9 192.22
78 Pt Platinum 6 10 195.08
79 Au Gold 6 11 196.97
80 Hg Mercury 6 12 200.59
81 Tl Thallium 6 13 204.38
82 Pb Lead 6 14 207.2
83 Bi Bismuth 6 15 208.98
84 Po Polonium 6 16 -
85 At Astatine 6 17 -
86 Rn Radon 6 18 -
87 Fr Francium 7 1 -
88 Ra Radium 7 2 -
89 Ac Actinium 7 3 -
90 Th Thorium 7 - 232.04
91 Pa Protactinium 7 - 231.04
92 U Uranium 7 - 238.03
93 Np Neptunium 7 - -
94 Pu Plutonium 7 - -
95 Am Americium 7 - -
96 Cm Curium 7 - -
97 Bk Berkelium 7 - -
98 Cf Californium 7 - -
99 Es Einsteinium 7 - -
100 Fm Fermium 7 - -
101 Md Mendelevium 7 - -
102 No Nobelium 7 - -
103 Lr Lawrencium 7 - -
104 Rf Rutherfordium 7 4 -
105 Db Dubnium 7 5 -
106 Sg Seaborgium 7 6 -
107 Bh Bohrium 7 7 -
108 Hs Hassium 7 8 -
109 Mt Meitnerium 7 9 -
110 Ds Darmstadtium 7 10 -
111 Rg Roentgenium 7 11 -
112 Cn Copernicium 7 12 -
113 Nh Nihonium 7 13 -
114 Fl Flerovium 7 14 -
115 Mc Moscovium 7 15 -
116 Lv Livermorium 7 16 -
117 Ts Tennessine 7 17 -
118 Og Oganesson 7 18 -
"""
