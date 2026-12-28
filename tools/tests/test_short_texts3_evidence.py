"""Third batch of short texts, Command of Evidence (short_texts3_evidence.py).

For GRAPHS every option is worked out again from the display as stored: ``READINGS`` holds, for
the four options of each question in the order they are written, a verdict (True for an accurate
reading, False for a misreading) and the reading itself as an expression over the stored values.
``v(row, column)`` is one value; for a bar chart the row is the category and the column the
series, for a line graph the row is the place on the horizontal axis. Every number printed in an
option has to appear in its expression, so an option cannot carry a figure that nobody checked.

Run from the repo root:  python3 -m unittest tools.tests.test_short_texts3_evidence
"""
from __future__ import annotations

import ast
import collections
import json
import random
import re
import unittest

from tools.tests import helpers  # noqa: F401  (puts tools/ on the path)
from content_gen import figures as F, short_texts as S, short_texts2 as T, short_texts3_evidence as M, util

READINGS = {
    "Rye Before Corn": [
        (True, "v('Steep','Bare') == 14 and v('Steep','Rye') == 6"),
        (True, "v('Steep','Bare') == 14 and v('Moderate','Bare') == 8"),
        (False, "v('Steep','Bare') == 14 and v('Steep','Rye') == 2"),
        (True, "v('Steep','Rye') == 6 == max(col('Rye'))"),
    ],
    "Following the Sun": [
        (True, "v(8,'Turning') == 400 and v(8,'Fixed') == 200"),
        (False, "v(8,'Turning') == 600 == v(8,'Fixed')"),
        (True, "v(8,'Turning') == 400 and v(12,'Turning') - v(8,'Turning') == 200"),
        (False, "v(8,'Turning') == 500 and v(8,'Fixed') == 200"),
    ],
    "The Book Cart": [
        (True, "[v('First',c) for c in cols] == [12, 21] and [v('Fifth',c) for c in cols] == [22, 23]"),
        (True, "v('Third','After') == 24 == max(col('After'))"),
        (False, "v('First','After') == max(col('After'))"),
        (True, "v('Fifth','Before') == 22 and v('First','Before') == 12"),
    ],
    "Was It Baker or a Baker?": [
        (True, "[v('1 hour','Names'), v('1 week','Names')] == [60, 20] and [v('1 hour','Jobs'), v('1 week','Jobs')] == [80, 60]"),
        (True, "v('1 hour','Names') == 60 and v('1 hour','Jobs') == 80"),
        (False, "v('1 week','Names') == 40 and v('1 week','Jobs') == 70"),
        (False, "abs((v('1 hour','Names') - v('1 week','Names')) - (v('1 hour','Jobs') - v('1 week','Jobs'))) <= 5"),
    ],
    "What the Box Says": [
        (True, "v('Farm Harvest','Sugar') == 12 == v('Candy Loops','Sugar')"),
        (True, "v('Farm Harvest','Fiber') == 6 and v('Candy Loops','Fiber') == 1"),
        (False, "v('Bran Squares','Sugar') == 12 == v('Candy Loops','Sugar')"),
        (True, "v('Bran Squares','Sugar') == 5 < v('Candy Loops','Sugar') / 2"),
    ],
    "Two Bays": [
        (True, "[v(2005,'South Bay'), v(2020,'South Bay')] == [300, 500] and [v(2005,'North Bay'), v(2020,'North Bay')] == [300, 100]"),
        (True, "v(2005,'South Bay') == 300 == v(2005,'North Bay') and v(2000,'South Bay') > 300"),
        (False, "v(2020,'South Bay') > v(2005,'South Bay') and v(2020,'North Bay') > v(2005,'North Bay')"),
        (True, "v(2020,'North Bay') == 100 == min(everything) and everything.count(100) == 1"),
    ],
    "Boxes in a Damp Warehouse": [
        (True, "v('Thick card','Dry') == 100 and v('Thick card','Damp') == 40 == v('Plastic','Damp') / 2"),
        (True, "v('Thin card','Dry') == 40 == min(col('Dry')) and v('Thin card','Damp') == 20 == min(col('Damp'))"),
        (False, "v('Waxed card','Dry') == 100 and v('Waxed card','Damp') == 60 < v('Plastic','Damp')"),
        (True, "v('Plastic','Dry') == 80 == v('Plastic','Damp')"),
    ],
    "Walking Together": [
        (True, "v('Week 24','Group') == 60 and v('Week 24','Alone') == 20"),
        (True, "v('Week 4','Alone') == 80 and v('Week 24','Alone') == 20"),
        (False, "v('Week 24','Group') == 80 and v('Week 24','Alone') == 40"),
        (True, "v('Week 12','Group') == v('Week 8','Group')"),
    ],
    "Apartments by the Station": [
        (True, "v(2017,'Harbor') * 1000 == 5000 and v(2023,'Harbor') * 1000 == 20000 and v(2017,'Mill Street') * 1000 == 15000 == v(2023,'Mill Street') * 1000"),
        (True, "v(2015,'Mill Street') * 1000 == 15000 and v(2015,'Mill Street') == 3 * v(2015,'Harbor')"),
        (False, "v(2023,'Mill Street') > v(2017,'Mill Street') and v(2023,'Harbor') > v(2017,'Harbor')"),
        (True, "v(2021,'Mill Street') * 1000 == 15000 == v(2021,'Harbor') * 1000"),
    ],
    "A Door for Small Crabs": [
        (True, "v('Two rings','Large') == 94 and v('No ring','Large') == 95"),
        (True, "v('Two rings','Small') == 40 and v('No ring','Small') == 210"),
        (False, "v('Two rings','Large') == 210 > 2 * v('No ring','Large')"),
        (True, "v('One ring','Large') == 96 and v('One ring','Small') == 90"),
    ],
    "Counting to Three": [
        (True, "[v('1 second','Grade 4'), v('5 seconds','Grade 4')] == [30, 60] and [v('1 second','Grade 8'), v('5 seconds','Grade 8')] == [20, 50]"),
        (True, "v('3 seconds','Grade 4') == 50 and v('3 seconds','Grade 8') == 40"),
        (False, "[v('1 second','Grade 4'), v('5 seconds','Grade 4')] == [30, 60] and v('1 second','Grade 8') == 50 == v('5 seconds','Grade 8')"),
        (True, "all(v(r,'Grade 4') > v(r,'Grade 8') for r in rows)"),
    ],
    "Four Ways to Boil Water": [
        (True, "v('Microwave','Minutes') == 11 > v('Gas stove','Minutes') and v('Microwave','Watt-hours') == 190 and v('Gas stove','Watt-hours') == 290"),
        (True, "v('Kettle','Minutes') == 4 and v('Kettle','Watt-hours') == 110 == min(col('Watt-hours'))"),
        (False, "v('Gas stove','Minutes') == 11 == max(col('Minutes')) and v('Gas stove','Watt-hours') < v('Microwave','Watt-hours')"),
        (True, "v('Induction','Minutes') - v('Kettle','Minutes') == 1 and v('Induction','Watt-hours') == 125 and v('Kettle','Watt-hours') == 110"),
    ],
    "Getting to Work in Varley": [
        (True, "v('Bus','2010') == 20 == v('Bus','2020') and v('Walk','2010') == 10 == v('Walk','2020')"),
        (True, "v('Bike','2010') == 10 and v('Bike','2020') == 30"),
        (False, "[v('Car','2010'), v('Car','2020')] == [60, 40] and [v('Bus','2010'), v('Bus','2020')] == [20, 10]"),
        (True, "all(v('Car',c) == max(col(c)) and col(c).count(v('Car',c)) == 1 for c in cols)"),
    ],
    "Tablet or Patch": [
        (True, "v(8,'Patch') == 4 and v(8,'Tablet') == 8"),
        (True, "v(4,'Tablet') == 2 < min(col('Patch'))"),
        (False, "all(v(h,'Patch') < v(h,'Tablet') for h in (2, 4, 6, 8))"),
        (True, "[v(0,'Tablet'), v(2,'Tablet')] == [8, 4] and [v(0,'Patch'), v(2,'Patch')] == [8, 6]"),
    ],
    "Unlearning Salt": [
        (True, "v(12,'Low salt diet') == 6 and v(12,'Usual diet') == 10"),
        (True, "v(0,'Low salt diet') == 10 == v(0,'Usual diet')"),
        (True, "all(v(8,c) == v(12,c) for c in cols)"),
        (False, "v(12,'Low salt diet') == 6 and v(12,'Usual diet') == 8"),
    ],
    "Guess Your Grade": [
        (True, "v('Highest','Predicted') == 82 and v('Highest','Earned') == 89"),
        (True, "v('Lowest','Predicted') == 71 and v('Lowest','Earned') == 48"),
        (False, "v('Highest','Predicted') == 77 and v('Highest','Earned') == 76"),
        (True, "all(v('Highest',c) == max(col(c)) for c in cols)"),
    ],
    "By Rail or by Road": [
        (True, "v('100','Train') == 40 and v('100','Truck') == 20 and v('1,000','Train') == 80 and v('1,000','Truck') == 140"),
        (True, "v('100','Truck') == 20 and v('400','Truck') == 60 and v('1,000','Truck') == 140"),
        (True, "v('400','Train') == 60 == v('400','Truck')"),
        (False, "all(v(r,'Train') < v(r,'Truck') for r in rows)"),
    ],
    "Drops and Sprays": [
        (True, "v(30,'Sprinkler') == 50 == v(30,'Drip')"),
        (True, "v(10,'Drip') == 30 and v(10,'Sprinkler') == 10"),
        (False, "v(20,'Sprinkler') == 50 == v(20,'Drip')"),
        (True, "v(20,'Drip') == v(30,'Drip')"),
    ],
    "Calling Over Engines": [
        (True, "[v('Near','Low calls'), v('None','Low calls')] == [10, 40] and [v('Near','High calls'), v('None','High calls')] == [30, 10]"),
        (True, "[v(r,'Low calls') for r in ('Near', 'Far off', 'None')] == [10, 20, 40]"),
        (True, "v('None','Low calls') == 40 and v('None','High calls') == 10"),
        (False, "v('Far off','High calls') > v('Far off','Low calls')"),
    ],
    "The Refundable Deposit": [
        (True, "v('$50','Finished') == 300 == v('None','Finished')"),
        (True, "v('$50','Enrolled') == 400 and v('$50','Finished') == 300"),
        (True, "v('$10','Finished') == 480 == max(col('Finished'))"),
        (False, "v('$50','Finished') == 400 and v('None','Finished') == 5000"),
    ],
    "Slow Is Not Weak": [
        (True, "v('90 days','With ash') == 50 and v('90 days','Plain') == 40"),
        (True, "v('3 days','With ash') == 10 == v('3 days','Plain') / 2"),
        (False, "v('28 days','With ash') == 50 and v('28 days','Plain') == 40"),
        (True, "v('90 days','Plain') == 40 == v('28 days','Plain')"),
    ],
    "Ten Minutes on Foot": [
        (True, "v('Eastgate','Grocery') == 35 and v('Hillcrest','Grocery') == 78 and v('Old Town','Grocery') == 97"),
        (True, "v('Eastgate','Park') == 92 and v('Hillcrest','Park') == 85 and v('Old Town','Park') == 61"),
        (False, "v('Eastgate','Grocery') == 40 and v('Old Town','Grocery') == 93 and v('Hillcrest','Grocery') == 88"),
        (True, "v('Hillcrest','Bus') == min(col('Bus'))"),
    ],
    "At the Foot of the Bed": [
        (True, "[v('Ward A',c) for c in cols] == [12, 4] and [v('Ward B',c) for c in cols] == [10, 6] and [v('Ward C',c) for c in cols] == [12, 12]"),
        (False, "all(v(r,'After') < v(r,'Before') for r in rows)"),
        (True, "v('Ward C','Before') == v('Ward A','Before') > v('Ward B','Before')"),
        (True, "v('Ward B','After') == 6 and v('Ward A','After') == 4"),
    ],
    "Four Short Evenings": [
        (True, "v(8,'One evening') == 10 and v(8,'Four evenings') == 40"),
        (True, "v(0,'One evening') == 60 and v(0,'Four evenings') == 50"),
        (False, "v(2,'One evening') > v(2,'Four evenings')"),
        (True, "v(8,'Four evenings') >= v(4,'Four evenings')"),
    ],
    "Farms by Size": [
        (True, "v('5,000+','2017') * 1000 == 26000 and v('5,000+','2022') * 1000 == 27000 and '5,000' in '5,000+'"),
        (True, "v('1–49','2017') * 1000 == 856000 and v('1–49','2022') * 1000 == 802000 and 50 == 49 + 1"),
        (False, "v('1,000–4,999','2017') * 1000 == 133000 and v('1,000–4,999','2022') * 1000 == 147000"),
        (True, "all(v('1–49',c) == max(col(c)) for c in ('2017', '2022')) and 50 == 49 + 1"),
    ],
    "Shade for the Herd": [
        (True, "v(60,'Open') == 70 == v(60,'Shaded') and v(70,'Open') == 70 == v(70,'Shaded')"),
        (True, "v(100,'Shaded') == 60 and v(100,'Open') == 50"),
        (True, "v(80,'Shaded') == 70 == v(60,'Shaded')"),
        (False, "v(70,'Open') == 70 == v(70,'Shaded') and v(80,'Open') == 70 == v(80,'Shaded')"),
    ],
    "Gone or Gone North": [
        (True, "[v(2000,'Southport'), v(2020,'Southport')] == [50, 10] and [v(2000,'Northport'), v(2020,'Northport')] == [10, 50]"),
        (True, "v(2000,'Southport') == 50 and v(2020,'Southport') == 10 and all(v(y,'Southport') - v(y + 5,'Southport') == 10 for y in (2000, 2005, 2010, 2015))"),
        (False, "v(2010,'Northport') > v(2010,'Southport')"),
        (True, "v(2005,'Northport') == 10 == v(2000,'Northport')"),
    ],
    "Examples First": [
        (True, "[v('Beginners',c) for c in cols] == [70, 40] and v('Advanced','Solving') == 80 and v('Advanced','Studying') == 60"),
        (True, "v('Beginners','Studying') == 70 and v('Advanced','Studying') == 60"),
        (True, "v('Advanced','Solving') == 80 == max(everything)"),
        (False, "all(v(r,'Studying') > v(r,'Solving') for r in rows)"),
    ],
    "Plugged In, Doing Nothing": [
        (True, "v('Printer','Idle') == 40 and v('Printer','In use') == 20"),
        (True, "v('TV','In use') == 120 and v('TV','Idle') == 20"),
        (False, "v('Speaker','Idle') == 40 and v('Speaker','In use') == 20"),
        (True, "v('Game box','Idle') == 60 == max(col('Idle')) and col('Idle').count(60) == 1"),
    ],
    "Two Coats of Blue": [
        (True, "v(6,'Oil') == 40 and v(6,'Latex') == 80"),
        (False, "v(4,'Oil') == 40 and v(4,'Latex') == 80"),
        (True, "v(2,'Latex') == 100 and v(2,'Oil') == 80"),
        (True, "all(v(y,'Oil') - v(y + 2,'Oil') == 20 for y in (0, 2, 4, 6))"),
    ],
    "What the Water Takes": [
        (True, "v('Boiled','Broccoli') == 40 and v('Steamed','Broccoli') == 80 == v('Microwaved','Broccoli')"),
        (True, "v('Boiled','Potatoes') == 60 and v('Boiled','Broccoli') == 40"),
        (True, "max(col('Broccoli')) < 100"),
        (False, "v('Boiled','Potatoes') > v('Steamed','Potatoes')"),
    ],
    "Bikes at Noon": [
        (True, "v(8,'Members') == 60 == v(18,'Members') == max(col('Members')) and v(14,'Visitors') == 50 == max(col('Visitors')) and (18 - 12, 14 - 12) == (6, 2)"),
        (True, "v(10,'Members') == 20 == v(10,'Visitors')"),
        (False, "v(14,'Members') == max(col('Members')) and v(14,'Visitors') == max(col('Visitors')) and 14 - 12 == 2"),
        (True, "v(12,'Visitors') == 40 == 4 * v(8,'Visitors')"),
    ],
    "Two Hospitals": [
        (True, "[v('Mild cases',c) for c in cols] == [98, 96] and [v('Severe cases',c) for c in cols] == [80, 70]"),
        (True, "v('All patients','Valley') == 93 and v('All patients','City') == 84"),
        (False, "share_of_severe('City') == 80 and share_of_severe('Valley') == 70"),
        (True, "all(v('Mild cases',c) > v('Severe cases',c) for c in cols)"),
    ],
    "Quite Certain": [
        (True, "v('Certain','Months later') == 60 and v('Unsure','Months later') == 50"),
        (True, "v('Certain','At once') == 90 and v('Certain','Months later') == 60"),
        (True, "v('Certain','At once') == 90 and v('Unsure','At once') == 50"),
        (False, "v('Unsure','Months later') == 60 and v('Certain','Months later') == 50"),
    ],
    "The Wider Road": [
        (True, "v(2016,'Route 60') == 40 == v(2010,'Route 60')"),
        (True, "v(2012,'Route 60') == 20 == v(2010,'Route 60') / 2 and 'Route 60' in cols"),
        (True, "all(v(y,'Route 60') > v(y,'Back road') for y in (2010, 2012, 2014, 2016, 2018))"),
        (False, "v(2018,'Route 60') == 50 > v(2010,'Route 60')"),
    ],
    "Corn with Beans": [
        (True, "[v('Mixed',c) for c in cols] == [4.2, 1.3] and [v('Divided',c) for c in cols] == [3.0, 1.0]"),
        (True, "v('Mixed','Corn') == 4.2 and v('All corn','Corn') == 6.0"),
        (False, "v('Mixed','Corn') == v('All corn','Corn') and v('Mixed','Beans') == 1.3"),
        (True, "v('Divided','Corn') == v('All corn','Corn') / 2 and v('Divided','Beans') == v('All beans','Beans') / 2"),
    ],
    "The Edge of the Reserve": [
        (True, "v('Next to it','2005') == 38 and v('Next to it','2020') == 62"),
        (True, "v('Reserve','2005') == 40 and v('Reserve','2020') == 90 > 2 * 40"),
        (True, "v('Far away','2020') == 39 and v('Far away','2005') == 41"),
        (False, "v('Next to it','2020') == 38 == v('Next to it','2005')"),
    ],
    "While School Is Out": [
        (True, "all(v('Grade 1',c) == 50 and v('Grade 2',c) == 40 for c in cols) and all(v(s,'Poorer') == 0 < v(s,'Wealthier') for s in ('First summer', 'Second summer'))"),
        (True, "[v(r,'Wealthier') for r in ('Grade 1', 'Grade 2', 'First summer', 'Second summer')] == [50, 40, 10, 20]"),
        (False, "all(v(s,'Poorer') < 0 for s in ('First summer', 'Second summer')) and [v('First summer','Wealthier'), v('Second summer','Wealthier')] == [10, 20]"),
        (True, "v('Grade 2','Poorer') == 40 and v('Grade 1','Poorer') == 50"),
    ],
    "Better Than Average": [
        (True, "v(0,'Light users') == 10 and v(4,'Light users') == 20"),
        (True, "v(0,'Heavy users') == 50 and v(2,'Heavy users') == 40"),
        (False, "v(0,'Light users') == 10 and v(8,'Light users') == 40"),
        (True, "v(8,'Light users') == 20 and v(8,'Heavy users') == 40"),
    ],
    "A Bridge on Their Backs": [
        (True, "v('Aluminum','Load') == 500 > v('Steel','Load') / 2 and v('Steel','Load') == 900 and v('Aluminum','Weight') == v('Steel','Weight') / 3"),
        (True, "v('Steel','Load') == 900 == 9 * v('Oak','Load') and 1.7 < v('Steel','Load') / v('Aluminum','Load') < 2"),
        (False, "v('Aluminum','Load') == 900 == v('Steel','Load') and v('Aluminum','Weight') == v('Steel','Weight') / 3"),
        (True, "v('Oak','Weight') == 4 < v('Aluminum','Weight') / 2"),
    ],
    "The Emptiest Bus": [
        (True, "v('8','Riders') == 650 == min(col('Riders')) and v('8','No car (%)') == 81"),
        (True, "v('3','Riders') == 2400 == max(col('Riders'))"),
        (False, "no_car('8') == 650 and seats_filled('8') == 81"),
        (True, "v('12','Riders') < v('3','Riders') / 2 and v('12','Riders') - v('8','Riders') > 300"),
    ],
    "Somewhere Sunnier": [
        (True, "v(24,'Moved') == 6 == v(24,'Stayed')"),
        (True, "v(0,'Moved') == 10 and v(0,'Stayed') == 6"),
        (False, "v(6,'Moved') == 6 == v(6,'Stayed')"),
        (True, "v(0,'Stayed') == 6 == v(24,'Stayed')"),
    ],
    "The Twelfth Hour": [
        (True, "[v('1 to 4','Full staff'), v('9 to 12','Full staff')] == [2, 4] and [v('1 to 4','Short staff'), v('9 to 12','Short staff')] == [2, 10]"),
        (True, "v('9 to 12','Full staff') == 4 == 2 * v('1 to 4','Full staff')"),
        (False, "v('9 to 12','Full staff') - v('1 to 4','Full staff') == v('9 to 12','Short staff') - v('1 to 4','Short staff')"),
        (True, "v('1 to 4','Full staff') == 2 == v('1 to 4','Short staff')"),
    ],
    "Sipping Slowly": [
        (True, "v('Slow juice','Minutes') == 9 and v('Juice','Minutes') == 2 and v('Slow juice','Fullness') == 3 == v('Juice','Fullness')"),
        (True, "[v('Slices',c) for c in cols] == [9, 8] and [v('Juice',c) for c in cols] == [2, 3]"),
        (True, "[v('Applesauce',c) for c in cols] == [6, 5] and all(v('Juice',c) < v('Applesauce',c) < v('Slices',c) for c in cols)"),
        (False, "v('Slow juice','Fullness') == 9 and v('Slices','Fullness') == 8"),
    ],
    "Late to the Table": [
        (True, "v(1980,'Bloom') == 120 and v(2020,'Bloom') == 90 and set(col('Hatch')) == {130}"),
        (True, "[v(y,'Bloom') for y in (1980, 1990, 2000, 2010, 2020)] == [120, 110, 100, 90, 90]"),
        (True, "v(1980,'Bloom') == 120 and v(1980,'Hatch') == 130"),
        (False, "all(v(1980,c) - v(2020,c) == 30 for c in cols)"),
    ],
    "Degrees by Decade": [
        (True, "col('Men') == sorted(col('Men')) and v('1970','Men') == 14.1 and v('2020','Men') == 36.7"),
        (True, "[v('1970',c) for c in cols] == [14.1, 8.2] and v('2020','Women') == 38.3 and v('2020','Men') == 36.7"),
        (True, "col('Women') == sorted(col('Women')) and v('1970','Women') == 8.2 and v('2020','Women') == 38.3"),
        (False, "v('2000','Men') == 30.3 and v('2010','Men') == 27.8"),
    ],
    "Blaming the Battery": [
        (True, "v('20°F','Heater off') == 200 and v('70°F','Heater off') - v('20°F','Heater off') == 50 and v('20°F','Heater on') == 100"),
        (True, "[v(r,'Heater on') for r in ('70°F', '45°F', '20°F')] == [250, 200, 100]"),
        (True, "v('70°F','Heater off') == 250 and v('20°F','Heater off') == 200"),
        (False, "v('20°F','Heater on') == 200 == v('20°F','Heater off') and v('70°F','Heater off') - 200 == 50"),
    ],
    "One Word on the Label": [
        (True, "v(4,'Paper') == 20 and v(4,'Aluminum') == 100"),
        (True, "all(v(n,'Paper') - v(n + 1,'Paper') == 20 for n in (0, 1, 2, 3))"),
        (False, "v(1,'Paper') == 20 and v(1,'Aluminum') == 100"),
        (True, "v(4,'Aluminum') == v(1,'Aluminum')"),
    ],
    "Close to Home": [
        (True, "v('Over 20','Rate') == 5.0 == max(col('Rate')) and v('Under 5','Rate') == 2.1 == min(col('Rate')) and '20' in 'Over 20'"),
        (True, "v('Under 5','Crashes') == 840 > v('5 to 20','Crashes') + v('Over 20','Crashes') and v('Over 20','Crashes') == 150"),
        (True, "v('5 to 20','Crashes') == 310 and v('Over 20','Crashes') == 150 and 1.9 < 310 / 150 < 2.2"),
        (False, "v('Under 5','Rate') == 840 == max(col('Rate')) and v('Over 20','Rate') == 150"),
    ],
    "Paid to Play": [
        (True, "v('Small','Fun tasks') == 20 and v('None','Fun tasks') == 30"),
        (True, "v('Large','Fun tasks') == 40 and v('None','Fun tasks') == 30"),
        (True, "v('Small','Dull tasks') == 20 and v('None','Dull tasks') == 10"),
        (False, "all(v('Small',c) < v('None',c) for c in cols)"),
    ],
}


def number(text):
    return float(str(text).replace(",", "").lstrip("$"))


class Display:
    """The values of a stored display, by row and column."""

    def __init__(self, stimulus):
        self.cells, self.rows, self.cols, self.kind = {}, [], [], "table"
        if stimulus["type"] == "table":
            table = stimulus["table"]
            self.cols = table["headers"][1:]
            for row in table["rows"]:
                self.rows.append(row[0])
                for name, cell in zip(self.cols, row[1:], strict=True):
                    self.cells[row[0], name] = number(cell)
            return
        fig = stimulus["figure"]
        self.ticks = [t["value"] if isinstance(t, dict) else t for t in fig["y_ticks"]]
        if "bars" in fig:
            self.kind = "bars"
            self.rows = fig["bars"]["categories"]
            for s in fig["bars"]["series"]:
                self.cols.append(s["label"])
                for name, value in zip(self.rows, s["values"], strict=True):
                    self.cells[name, s["label"]] = value
        else:
            self.kind = "lines"
            self.rows = [x for x, _ in fig["lines"][0]["points"]]
            for ln in fig["lines"]:
                self.cols.append(ln["label"])
                for x, y in ln["points"]:
                    self.cells[x, ln["label"]] = y

    def read(self, expression):
        """Whether a reading holds. A reading of something the display does not show (the share of
        severe cases, seats filled) is a misreading, whatever its numbers."""
        absent = lambda name: None
        scope = {"v": lambda r, c: self.cells[r, c], "col": lambda c: [self.cells[r, c] for r in self.rows],
                 "rows": self.rows, "cols": self.cols, "everything": list(self.cells.values()),
                 "share_of_severe": absent, "no_car": absent, "seats_filled": absent}
        return bool(eval(expression, scope))  # noqa: S307  (our own strings, above)


def numbers_in(text):
    return [number(n) for n in re.findall(r"\d[\d,]*\.\d+|\d[\d,]*\d|\d", text)]


def literals(expression):
    """Every number an expression mentions, in its values and in the row and column names it uses."""
    found = set()
    for node in ast.walk(ast.parse(expression, mode="eval")):
        if isinstance(node, ast.Constant):
            found.update(numbers_in(node.value) if isinstance(node.value, str) else [float(node.value)])
    return found


def choices(row):
    return [row[-3]] + [w for w, _ in row[-2]]


class GraphTests(unittest.TestCase):
    def test_every_option_is_worked_out_again_from_the_display(self):
        self.assertEqual([row[1] for row in M.GRAPHS], list(dict.fromkeys(row[1] for row in M.GRAPHS)))
        self.assertEqual({row[1] for row in M.GRAPHS}, set(READINGS))
        for row in M.GRAPHS:
            shown = Display(row[3])
            for option, (accurate, expression) in zip(choices(row), READINGS[row[1]], strict=True):
                self.assertEqual(shown.read(expression), accurate, (row[1], option))

    def test_every_number_in_an_option_is_in_its_reading(self):
        for row in M.GRAPHS:
            for option, (_, expression) in zip(choices(row), READINGS[row[1]], strict=True):
                missing = set(numbers_in(option)) - literals(expression)
                self.assertFalse(missing, (row[1], option, missing))

    def test_right_is_accurate_and_wrong_ones_are_of_both_kinds(self):
        """The right option reads the display correctly; among the wrong ones there is an accurate
        reading that misses the claim and a misreading, and the note says which is which."""
        for row in M.GRAPHS:
            verdicts = [accurate for accurate, _ in READINGS[row[1]]]
            self.assertTrue(verdicts[0], row[1])
            self.assertIn(True, verdicts[1:], row[1])
            self.assertIn(False, verdicts[1:], row[1])
            for (_, note), accurate in zip(row[-2], verdicts[1:], strict=True):
                self.assertEqual(note.startswith("This is accurate"), accurate, (row[1], note))

    def test_values_quoted_from_a_graph_lie_on_a_grid_line(self):
        for row in M.GRAPHS:
            shown = Display(row[3])
            if shown.kind != "table":
                for value in shown.cells.values():
                    self.assertIn(value, shown.ticks, (row[1], value))

    def test_displays_fit_a_phone(self):
        for row in M.GRAPHS:
            stimulus = row[3]
            if stimulus["type"] == "table":
                table = stimulus["table"]
                grid = [table["headers"]] + table["rows"]
                self.assertLessEqual(len(grid[0]), 4, row[1])
                widest = sum(max(len(r[i]) for r in grid) for i in range(len(grid[0])))
                self.assertLessEqual(widest, 34, row[1])
                continue
            fig = stimulus["figure"]
            self.assertEqual(F.validate(fig), [], row[1])
            self.assertLessEqual(len(fig["y_ticks"]), 11, row[1])
            self.assertLessEqual(F.text_width(fig["y_label"], 13), 180, row[1])
            self.assertLessEqual(F.text_width(fig["x_label"], 13), 280, row[1])
            shown = Display(stimulus)
            self.assertEqual(len(shown.cols), 2, row[1])
            if shown.kind == "bars":
                band = 240 / len(shown.rows)
                for name in shown.rows:
                    self.assertTrue(all(F.text_width(w, 10.5, bold=False) <= band - 2 for w in name.split()), name)

    def test_stems_name_the_display_and_blanks_come_last(self):
        kinds = collections.Counter()
        for tier, title, text, stimulus, ask, right, wrong, why in M.GRAPHS:
            kinds[Display(stimulus).kind] += 1
            self.assertIn("from the table" if stimulus["type"] == "table" else "from the graph", ask, title)
            filled = ask.endswith("complete the text?")
            self.assertEqual(text.count("______"), int(filled), title)
            self.assertEqual(text.endswith(" ______"), filled, title)
            for option in [right] + [w for w, _ in wrong]:
                self.assertTrue(option.endswith("."), option)
                self.assertEqual(option[0].islower() or option[0].isdigit(), filled, option)
        self.assertGreaterEqual(min(kinds["table"], kinds["bars"], kinds["lines"]), 12)

    def test_real_figures_name_their_source(self):
        """The two displays with real data, typed a second time from the source pages."""
        shown = {row[1]: row[3]["table"] for row in M.GRAPHS if row[1] in ("Farms by Size", "Degrees by Decade")}
        self.assertIn("Source: USDA, 2022 Census of Agriculture", shown["Farms by Size"]["caption"])
        self.assertEqual([[int(c) for c in r[1:]] for r in shown["Farms by Size"]["rows"]],
                         [[856, 802], [565, 531], [315, 288], [133, 120], [147, 133], [26, 27]])
        self.assertIn("Source: National Center for Education Statistics", shown["Degrees by Decade"]["caption"])
        self.assertEqual({r[0]: r[1:] for r in shown["Degrees by Decade"]["rows"]},
                         {"1970": ["14.1", "8.2"], "1980": ["20.9", "13.6"], "1990": ["24.4", "18.4"],
                          "2000": ["27.8", "23.6"], "2010": ["30.3", "29.6"], "2020": ["36.7", "38.3"]})


class ShapeTests(unittest.TestCase):
    ROWS = M.EVIDENCE + M.GRAPHS

    def test_counts_and_tiers(self):
        self.assertEqual((len(M.EVIDENCE), len(M.GRAPHS)), (45, 50))
        for rows in (M.EVIDENCE, M.GRAPHS):
            tiers = collections.Counter(row[0] for row in rows)
            self.assertEqual(set(tiers), {"easy", "medium", "hard"})
            self.assertAlmostEqual(tiers["easy"] / len(rows), 0.25, delta=0.03)
            self.assertAlmostEqual(tiers["hard"] / len(rows), 0.35, delta=0.03)

    def test_options_notes_and_texts(self):
        for row in self.ROWS:
            options = choices(row)
            notes = [n for _, n in row[-2]] + [row[-1]]
            self.assertEqual(len(set(options)), 4, row[1])
            self.assertEqual(len(set(notes)), 4, row[1])
            self.assertTrue(25 <= len(row[2].split()) <= 150, (len(row[2].split()), row[1]))

    def test_titles_and_right_answers_are_new(self):
        titles = [row[1] for row in self.ROWS]
        earlier = [row[2] if name == "IDEAS" else row[1] for batch in (S, T)
                   for name in ("WORDS", "COMPLETIONS", "EVIDENCE", "IDEAS", "NOTES", "PAIRS") for row in getattr(batch, name, [])]
        self.assertEqual(len(titles), len(set(titles)))
        self.assertFalse(set(titles) & set(earlier))
        rights = {row[-3] for row in self.ROWS}
        self.assertEqual(len(rights), 95)
        self.assertFalse(rights & {w for row in self.ROWS for w, _ in row[-2]})

    def test_quotations_come_only_from_invented_works(self):
        quoted = [row for row in M.EVIDENCE if row[3].startswith("Which quotation")]
        self.assertEqual(len(quoted), 12)
        for row in quoted:
            self.assertRegex(row[1], r"\(an invented (novel|poem|play|story|artist|composer)\)$")
            for option in choices(row):
                self.assertTrue(option.startswith("“") and option.endswith("”"), option)

    def test_support_and_weaken_are_both_asked(self):
        """The builder tags an item form:support when its question says "support", else form:weaken."""
        asks = [row[3] for row in M.EVIDENCE]
        self.assertTrue(all(("support" in a) != ("weaken" in a) for a in asks))
        self.assertGreaterEqual(sum("weaken" in a for a in asks), 12)

    def test_length_tells(self):
        """Rule 3, both ends: the right answer is the longest, and the shortest, 20 to 30% of the time."""
        for rows in (M.EVIDENCE, M.GRAPHS):
            longest = shortest = 0.0
            for row in rows:
                sizes = [len(o) for o in choices(row)]
                longest += (sizes[0] == max(sizes)) / sizes.count(max(sizes))
                shortest += (sizes[0] == min(sizes)) / sizes.count(min(sizes))
            self.assertTrue(0.2 <= longest / len(rows) <= 0.3, longest / len(rows))
            self.assertTrue(0.2 <= shortest / len(rows) <= 0.3, shortest / len(rows))

    def test_american_spelling(self):
        blob = json.dumps(self.ROWS, ensure_ascii=False)
        self.assertIsNone(re.search(r"\b(colour|centre|labelled|neighbour|favour|behaviour|travell|programme|grey|metres?|litres?)", blob, re.I))


class BuildTests(unittest.TestCase):
    def test_the_builder_deals_all_of_them(self):
        util.set_option_count(4)
        titles = {row[1] for row in M.GRAPHS}
        bodies = [(skill, tier, b) for skill, tier, b in S.bodies(random.Random(5)) if b.get("stimulus", {}).get("title") in titles]
        self.assertEqual(len(bodies), 50)
        for skill, tier, body in bodies:
            self.assertEqual(skill, "quantitative_evidence")
            self.assertEqual([p["type"] for p in body["stimulus"]["parts"]][1], "passage")
            helpers.assert_valid_body(self, body, body["stimulus"]["title"])


if __name__ == "__main__":
    unittest.main()
