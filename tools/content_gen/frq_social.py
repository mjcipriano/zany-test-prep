"""Free-response tasks for AP Macroeconomics, Microeconomics, Psychology and Human Geography.

One complete Section II for each exam in the format in force for May 2027, plus one extra task.
See ``free_response.py`` for the format, ``docs/fact-checks/frq-social.md`` for the official pages
read and the facts checked, and ``tools/tests/test_frq_social.py`` for the numbers worked again.

- Economics: a long question (10 points) and two short ones (5 points each); 60 minutes, reading
  period included, so a point is worth three minutes. The extra task is a second long question.
- Psychology: the Article Analysis Question (7 points, 25 minutes) and the Evidence-Based
  Question (7 points, 45 minutes). The extra task is an article with a correlational study.
- Human Geography: three questions of seven one-point parts in 75 minutes, with no stimulus, one
  and two. The extra task has two.

Every firm, country, town, researcher and study here is invented. The real places named in the
Human Geography model answers were checked.
"""
from __future__ import annotations

from . import figures as F
from .ap_core import passage, table


def _part(label, prompt, answer, *rows, drawn=None):
    part = {"label": label, "prompt": prompt, "rubric": [{"points": 1, "text": r} for r in rows], "answer": answer}
    if drawn:
        part["answer_stimulus"] = drawn
    return part


def _titled(title, part):
    """A table or graph with the name it goes by in a folded list of sources."""
    return {**part, "title": title}


def _set(title, *parts):
    return {"type": "set", "title": title, "parts": list(parts)}


ECON_DIRECTIONS = ("Draw your graphs on paper. Label every axis and every curve, and use arrows to show which way a curve moves. "
                   "Show your work for calculations. Where a part says “explain,” give the reason as well as the result.")


def _econ(id, kind, title, skill, minutes, parts, tips, stimulus=None):
    task = {"id": id, "kind": kind, "title": title, "minutes": minutes, "skill": skill, "calculator": True,
            "directions": ECON_DIRECTIONS, "parts": parts, "tips": tips}
    if stimulus:
        task["stimulus"] = stimulus
    return task



# ------------------------------------------------------------- the graphs of the economics model answers
#
# Drawn the way a student draws them: no numbers and no grid, only the names that the rubric asks for on the
# axes. Straight lines are (slope, height at zero), so every crossing is computed and none is typed.

def _st(label, eq, x0, x1, **style):
    return F.line(label, [(x, round(eq[0] * x + eq[1], 3)) for x in (x0, x1)], **style)


def _up(label, x, top=9.6):
    return F.line(label, [(x, 0), (x, top)])


def _meet(a, b):
    x = (b[1] - a[1]) / (a[0] - b[0])
    return round(x, 3), round(a[0] * x + a[1], 3)


def _move(a, b):
    """An arrow that shows which way a curve moves."""
    return F.line("", [a, b], arrows="end", color="ink")


def _sketch(caption, x_label, y_label, x_names, y_names, lines, alt, *, drops=(), dots=(), regions=(), notes=(), top=10, right=10):
    """``x_names`` and ``y_names`` are (place, name) on an axis; ``drops`` are points joined to both axes by dashed lines."""
    return F.stimulus(F.graph(caption, x_label, y_label, F.axis(0, right, ticks=x_names), F.axis(0, top, ticks=y_names), lines=lines,
                              points=[F.point(x, y, *name) for x, y, *name in dots], regions=regions, notes=notes, grid=False, alt=alt,
                              guides=[{"x": x, "y": y} for x, y in drops]))


def _recession():
    ad, sras, yf = (-1, 9), (1, 1), 6.3
    y1, pl1 = _meet(ad, sras)
    return _sketch("Norvania in a recession", "Real GDP", "Price level", [(y1, "Y1"), (yf, "Yf")], [(pl1, "PL1")],
                   [_st("AD", ad, 0.5, 8.3), _st("SRAS", sras, 0.5, 8), _up("LRAS", yf)],
                   "AD slopes down and SRAS slopes up. They cross at real GDP Y1 and price level PL1. LRAS is a vertical line at Yf, to the "
                   "right of Y1.", drops=[(y1, pl1)])


def _loanable():
    d1, d2, s = (-1, 9), (-1, 12), (1, 1)
    (q1, r1), (q2, r2) = _meet(d1, s), _meet(d2, s)
    return _sketch("The market for loanable funds", "Quantity of loanable funds", "Real interest rate", [(q1, "Q1"), (q2, "Q2")],
                   [(r1, "r1"), (r2, "r2")], [_st("D1", d1, 0.5, 8), _st("D2", d2, 2.5, 9.3, dashed=True), _st("S", s, 0.5, 8.2), _move((6.3, 3), (8.7, 3))],
                   "D1 slopes down and S slopes up. They cross at quantity Q1 and real interest rate r1. An arrow points right from D1 to D2, a "
                   "dashed curve. D2 crosses S at the larger quantity Q2 and the higher rate r2.", drops=[(q1, r1), (q2, r2)])


def _reserves():
    slope, low, high, sr = (-1.6, 11), 3, 5, 7.2
    bend = lambda rate: round((rate - slope[1]) / slope[0], 3)
    demand = lambda name, rate, **style: F.line(name, [(1.2, slope[0] * 1.2 + slope[1]), (bend(rate), rate), (9.6, rate)], **style)
    return _sketch("The reserve market", "Quantity of reserves", "Policy rate", [(sr, "Q1")], [(low, "PR1"), (high, "PR2")],
                   [demand("DR1", low), demand("DR2", high, dashed=True), _up("SR", sr), _move((8.4, 3.2), (8.4, 4.8))],
                   "DR1 slopes down and then becomes flat at PR1. DR2, dashed, follows the same slope and becomes flat at the higher rate PR2. An "
                   "arrow points up from the flat part of DR1 to the flat part of DR2. SR is one vertical line at Q1, and it crosses both curves "
                   "where they are flat.")


def _phillips():
    now, natural, expected = (5, 5), 6.5, 3
    slope = (now[1] - expected) / (now[0] - natural)
    sr = (slope, now[1] - slope * now[0])
    return _sketch("Tavara's Phillips curves", "Unemployment rate", "Inflation rate", [(now[0], "5%"), (natural, "6.5%")],
                   [(expected, "3%"), (now[1], "5%")], [_st("SRPC", sr, 2.4, 8.1), _up("LRPC", natural)],
                   "LRPC is a vertical line at 6.5% unemployment. SRPC slopes down and crosses LRPC at 3% inflation. Point X is on SRPC, to the left "
                   "of LRPC, at 5% unemployment and 5% inflation.", drops=[now, (natural, expected)], dots=[(*now, "X")])


def _supply_shock():
    ad, s1, s2 = (-1, 11), (1, -1), (1, 2)
    (yf, pl1), (y2, pl2) = _meet(ad, s1), _meet(ad, s2)
    return _sketch("Higher energy prices in Ostria", "Real GDP", "Price level", [(y2, "Y2"), (yf, "Yf")], [(pl1, "PL1"), (pl2, "PL2")],
                   [_st("AD", ad, 1.7, 9.3), _st("SRAS1", s1, 1.5, 9), _st("SRAS2", s2, 0.4, 7, dashed=True), _up("LRAS", yf), _move((3.8, 3.1), (1.4, 3.1))],
                   "AD slopes down, SRAS1 slopes up and LRAS is a vertical line at Yf. All three meet at price level PL1. An arrow points left from "
                   "SRAS1 to SRAS2, a dashed curve. SRAS2 crosses AD at Y2, to the left of Yf, and at the higher price level PL2.",
                   drops=[(yf, pl1), (y2, pl2)])


def _money():
    md, m1, m2 = (-1, 9.5), 3.8, 6.4
    i1, i2 = (round(md[0] * m + md[1], 3) for m in (m1, m2))
    return _sketch("The money market in Ostria", "Quantity of money", "Nominal interest rate", [(m1, "M1"), (m2, "M2")], [(i1, "i1"), (i2, "i2")],
                   [_st("MD", md, 0.8, 8.8), _up("MS1", m1), _up("MS2", m2), _move((4.1, 7.6), (6.1, 7.6))],
                   "MD slopes down. MS1 is a vertical line at M1 and crosses MD at the rate i1. An arrow points right from MS1 to MS2, a vertical "
                   "line at the larger quantity M2. MS2 crosses MD at the lower rate i2.", drops=[(m1, i1), (m2, i2)])


def _ferry(step):
    """The monopoly graph after part A(i), A(ii), A(iii) or A(iv): each part adds to the one before."""
    d, mr, mc, fixed = (-1, 10), (-2, 10), (1, 1), 8           # ATC = fixed/x + 1 + x/2 goes with this MC
    qm, cross = _meet(mr, mc)
    pm, (qs, ps) = d[0] * qm + d[1], _meet(d, mc)
    atc = lambda x: fixed / x + mc[1] + mc[0] * x / 2
    unit = round(atc(qm), 3)
    x_names, y_names, drops, regions = [(qm, "Qm")], [(0, "0")], [], []
    lines = [_st("D", d, 0, 9.3), _st("MR", mr, 0, 4.8), _st("MC", mc, 0.4, 7.8)]
    alt = ("D slopes down. MR starts at the same height on the vertical axis and falls more steeply, below D. MC slopes up. MC crosses MR "
           "above Qm on the horizontal axis.")
    if step >= 2:
        y_names, drops = [(pm, "Pm")], [(qm, pm)]
        alt += " Straight up from Qm, D is at the price Pm, above the point where MC crosses MR."
    if step >= 3:
        y_names.append((unit, "C"))
        lines.append(F.fn("ATC", atc, 1.05, 9.2, n=24))
        drops.append((qm, unit))
        regions = [F.area([(0, unit), (qm, unit), (qm, pm), (0, pm)], label="Profit", label_at=(0.75, (unit + pm) / 2))]
        alt += (" ATC is U-shaped and MC crosses it at its lowest point. At Qm, ATC is at C, below Pm. The rectangle from the vertical axis to Qm "
                "between C and Pm is shaded and labeled Profit.")
    if step >= 4:
        x_names.append((qs, "Qs"))
        alt += " MC crosses D above Qs, to the right of Qm."
    out = _sketch("Brightwell Ferries", "Passengers", "Price and cost ($)", x_names, y_names, lines, alt, drops=drops, regions=regions)
    if step == 1 or step >= 4:                                 # no price is asked for here, so the dashed line drops to the quantity only
        x, y = (qm, cross) if step == 1 else (qs, ps)
        out["figure"]["lines"].append(F.line("", [(x, y), (x, 0)], style="dashed", color="ink"))
    return out


def _hiring():
    d, s, l1 = (-1, 9), (1, 1), 4
    x, wage = _meet(d, s)
    assert x == l1                                             # so one falling line serves for the market and for the shop
    market = _sketch("The labor market", "Quantity of labor", "Wage", [(x, "L1")], [(wage, "$70")],
                     [_st("DL", d, 0.5, 8), _st("SL", s, 0.5, 8)],
                     "Labor market: DL slopes down and SL slopes up. They cross at a wage of $70 and a quantity of labor L1.", drops=[(x, wage)])
    shop = _sketch("Paloma's shop", "Quantity of labor (workers)", "Wage", [(l1, "4")], [(wage, "$70")],
                   [_st("MRP", d, 0.5, 8), F.line("SL = MFC", [(0, wage), (9.6, wage)], label_at=(8.2, wage + 0.7))],
                   "Paloma's shop: SL = MFC is a horizontal line at the same wage, $70. MRP slopes down and crosses it at 4 workers.", drops=[(l1, wage)])
    return _set("Two graphs, to be drawn side by side", market, shop)


def _lake():
    d, mpc, tax = (-3, 35), (3, 5), 6                          # bags in ten thousands, dollars a bag
    msc = (mpc[0], mpc[1] + tax)
    (qm, pm), (qs, ps) = _meet(d, mpc), _meet(d, msc)
    return _sketch("The market for lawn fertilizer", "Quantity of bags", "Price ($)", [(qs, "Qs"), (qm, "Qm")], [(pm, "Pm"), (ps, "Ps")],
                   [_st("D = MSB", d, 0.6, 7.6, label_at=(7.6, 15.5)), _st("S = MPC", mpc, 0.6, 7.4, label_at=(7.9, 24)), _st("MSC", msc, 0.6, 7.4), _move((6.7, mpc[0] * 6.7 + mpc[1] + 0.6), (6.7, msc[0] * 6.7 + msc[1] - 0.6))],
                   "D = MSB slopes down and S = MPC slopes up. They cross at quantity Qm and price Pm. MSC runs above S = MPC and parallel to it; an arrow "
                   "between them is labeled $6. MSC crosses D = MSB at the smaller quantity Qs and the higher price Ps.",
                   drops=[(qm, pm), (qs, ps)], notes=[{"x": 7.15, "y": 28.6, "text": "$6"}], top=40, right=9)


# A tulip grower's average variable cost a − bx + cx² and fixed cost; MC follows from them, so it passes through both minimums.
TULIP = {"a": 4.5, "b": 0.8, "c": 0.08, "fixed": 22.5, "q1": 6.5, "q2": 7.5}


def _tulip_costs():
    a, b, c, fixed = (TULIP[k] for k in ("a", "b", "c", "fixed"))
    avc = lambda x: a - b * x + c * x * x
    return avc, (lambda x: avc(x) + fixed / x), (lambda x: a - 2 * b * x + 3 * c * x * x)


def _tulip_market(shifted=False):
    _, _, mc = _tulip_costs()
    p1, p2 = round(mc(TULIP["q1"]), 3), round(mc(TULIP["q2"]), 3)
    d = (-1, p1 + 5)
    s1 = (1, p1 - 5)
    x2 = d[1] - p2
    s2 = (1, p2 - x2)
    x_names, y_names, drops = [(5, "Q1")], [(p1, "P1")], [(5, p1)]
    lines = [_st("D", d, 0.4, 8.6), _st("S1", s1, 1.2, 9)]
    alt = "Tulip market: D slopes down and S1 slopes up. They cross at quantity Q1 and price P1."
    if shifted:
        x_names.append((round(x2, 3), "Q2"))
        y_names.append((p2, "P2"))
        drops.append((round(x2, 3), p2))
        lines += [_st("S2", s2, 0.2, 6.4, dashed=True), _move((7.6, 7.2), (4.8, 7.2))]
        alt += " An arrow points left from S1 to S2, a dashed curve. S2 crosses D at the smaller quantity Q2 and the higher price P2."
    return _sketch("The tulip market", "Quantity of tulips", "Price", x_names, y_names, lines, alt, drops=drops)


def _tulip_grower(step):
    """The grower's graph after part A(i), A(ii), A(iii) or A(iv)."""
    avc, atc, mc = _tulip_costs()
    q1 = TULIP["q1"]
    p1, unit = round(mc(q1), 3), round(atc(q1), 3)
    x_names, y_names, drops, regions = [(0, "0")], [(p1, "P1")], [], []
    lines = [F.line("P1 = MR = D", [(0, p1), (9.8, p1)], label_at=(1.9, p1 + 0.6) if step < 3 else (1.7, p1 - 0.6))]
    alt = "Typical grower: P1 = MR = D is a horizontal line at the market price P1."
    if step >= 2:
        x_names, drops = [(q1, "q1")], [(q1, p1)]
        lines.append(F.fn("MC", mc, 3.4, 9.1, n=20))
        alt += " MC rises and crosses that line above the quantity q1."
    if step >= 3:
        lines += [F.fn("ATC", atc, 3.4, 9.6, n=20), F.fn("AVC", avc, 2.4, 9.2, n=20, label_at=(8.9, avc(8.9) - 0.7))]
        alt += (" ATC and AVC are U-shaped, with ATC higher, and MC crosses each at its lowest point. At q1, ATC is above P1 and AVC is below it.")
    if step >= 4:
        y_names.append((unit, "C"))
        drops.append((q1, unit))
        regions = [F.area([(0, p1), (q1, p1), (q1, unit), (0, unit)], label="Loss", label_at=(1.9, (p1 + unit) / 2))]
        alt += " The value of ATC at q1 is marked C. The rectangle from the vertical axis to q1 between P1 and C is shaded and labeled Loss."
    return _sketch("A typical grower", "Quantity of tulips", "Price and cost", x_names, y_names, lines, alt, drops=drops, regions=regions)


LONG, SHORT = "Long Free-Response Question", "Short Free-Response Question"

# ============================================================================ Macroeconomics

MACRO = [
    _econ("long-recession-spending", LONG, "Spending a Way out of a Recession", "mac_fiscal", 30, stimulus=passage(
        "The economy of Norvania is in a recession. Its current real output is $120 billion below its full-employment output. "
        "The marginal propensity to consume is 0.75. Norvania trades freely with other countries, financial capital moves freely "
        "across its borders, and the exchange rate of its currency, the norv, is flexible."), parts=[
        _part("A", "Draw a correctly labeled graph of aggregate demand, short-run aggregate supply and long-run aggregate supply. "
                   "Show the current equilibrium real output and price level, labeled Y1 and PL1, and full-employment output, labeled Yf.",
              "The vertical axis is the price level and the horizontal axis is real GDP. AD slopes down and SRAS slopes up. They cross "
              "at a point from which one dashed line runs left to PL1 and another runs down to Y1. LRAS is a vertical line standing to "
              "the right of that crossing, and it meets the horizontal axis at Yf. The distance from Y1 to Yf is the $120 billion "
              "recessionary gap.",
              "Axes labeled price level and real GDP (or real output), a downward-sloping AD, an upward-sloping SRAS, and Y1 and PL1 "
              "marked at their intersection. Do not accept “price” and “quantity” as the axis labels: those belong to a single market.",
              "A vertical LRAS to the right of Y1, labeled Yf where it meets the horizontal axis. Do not accept an LRAS that passes "
              "through the AD-SRAS intersection or stands to its left.", drawn=_recession()),
        _part("B(i)", "Suppose the government raises its purchases of goods and services to close the output gap, and the price level "
                      "does not change. Calculate the smallest increase in government spending that would close the gap. Show your work.",
              "Spending multiplier = 1 ÷ (1 − 0.75) = 1 ÷ 0.25 = 4. Increase in spending = $120 billion ÷ 4 = $30 billion.",
              "$30 billion, with work shown: a multiplier of 4 and $120 billion divided by 4, or $120 billion × 0.25. The number with no "
              "work does not earn the point."),
        _part("B(ii)", "If the government cut lump-sum taxes by the amount you found in part B(i) instead of raising its spending, would "
                       "aggregate demand rise by more, by less or by the same amount? Explain.",
              "By less. All $30 billion of government purchases is new spending from the first round. Households that receive a $30 billion "
              "tax cut save a quarter of it, so the first round of new spending is only $22.5 billion, and the later rounds build on that "
              "smaller start.",
              "Says by less AND explains that households save part of a tax cut, so the first round of spending is smaller than the tax cut. "
              "Accept a comparison of multipliers: 4 for spending and 3 for taxes. “The tax multiplier is smaller,” with no number and no "
              "reason, is not enough."),
        _part("C", "The government borrows to pay for the higher spending. Draw a correctly labeled graph of the loanable funds market in "
                   "Norvania and show the effect of the borrowing on the equilibrium real interest rate.",
              "The vertical axis is the real interest rate and the horizontal axis is the quantity of loanable funds. The demand curve D1 "
              "slopes down, the supply curve S slopes up, and they cross at the rate r1. The government's borrowing moves demand to the "
              "right, from D1 to D2, with an arrow between the two curves. D2 crosses S at a higher point, and the rate there is r2, above r1.",
              "Axes labeled real interest rate and quantity of loanable funds, a downward-sloping demand curve, an upward-sloping supply "
              "curve, and the first equilibrium rate marked on the axis. Do not accept “nominal interest rate” or “quantity of money.”",
              "Demand shifts to the right and the new equilibrium real interest rate is marked above the first. Also accept a leftward "
              "shift of supply (government borrowing treated as lower national saving) that leads to a higher rate. Shifting both curves "
              "does not earn the point.", drawn=_loanable()),
        _part("D(i)", "Based only on the change in the real interest rate you showed in part C, what happens to private firms' spending on "
                      "plant and equipment? Explain.",
              "It falls. A higher real interest rate raises the cost of borrowing to buy equipment, or the return given up by a firm "
              "that uses its own money. Some projects that were worth doing at r1 no longer earn enough to be worth doing at r2.",
              "Says investment falls AND links it to the higher cost of borrowing, or to fewer projects that would pay at the higher rate. "
              "If your rate fell in part C, a rise in investment explained consistently earns this point."),
        _part("D(ii)", "How does the change in part D(i) affect Norvania's long-run rate of economic growth? Explain.",
              "Growth slows. With less investment, the stock of machines and buildings grows more slowly than it would have. Workers "
              "then have less capital to work with, so potential output rises more slowly.",
              "Says long-run growth is slower AND gives the link: less investment means a smaller capital stock (slower capital "
              "accumulation) and so less productive capacity. Do not accept an answer based on a fall in aggregate demand. "
              "If you wrote that investment rises in part D(i), faster growth explained consistently earns this point."),
        _part("E(i)", "Based on the change in the real interest rate in part C, will the norv appreciate, depreciate or keep the same value "
                      "against other currencies?",
              "The norv will appreciate, because foreign savers want norvs to buy Norvania's higher-yielding assets.",
              "Says the norv appreciates. No explanation is required. If your rate fell in part C, “depreciate” earns this point."),
        _part("E(ii)", "What does the change in part E(i) do to Norvania's net exports? Explain.",
              "Net exports fall. With a stronger norv, foreigners must give up more of their own money for each good made in Norvania, so "
              "exports drop. Foreign goods cost Norvanians fewer norvs, so imports rise.",
              "Says net exports fall AND explains it by exports becoming more expensive to foreigners or imports becoming cheaper at home. "
              "If you wrote “depreciate” in part E(i), a rise in net exports explained consistently earns this point."),
    ], tips=["Aggregate demand and loanable funds are different graphs with different axes. Read which one the question asks for.",
             "Name the variable that links one step to the next: the real interest rate connects parts C, D and E."]),

    _econ("short-ample-reserves", SHORT, "Raising Rates with Ample Reserves", "mac_monetary", 15, stimulus=passage(
        "The banking system of Kestria holds ample reserves. Inflation in Kestria is well above the central bank's target, and the "
        "central bank decides to act."), parts=[
        _part("A", "Identify a specific change in an administered interest rate that the central bank would make to bring inflation down.",
              "The central bank would raise the interest rate it pays banks on the reserves they hold with it.",
              "Says the central bank raises the interest rate it pays on reserves. Raising its administered interest "
              "rates in general is accepted too. Do not accept raising only the discount rate, which leaves the flat part of demand where "
              "it "
              "was, or selling bonds, which is not a change in an administered rate."),
        _part("B", "Draw a correctly labeled graph of the reserve market in Kestria. Show the first equilibrium policy rate, labeled PR1, "
                   "and the effect of the action in part A on the policy rate, labeled PR2.",
              "The vertical axis is the policy rate and the horizontal axis is the quantity of reserves. The demand curve for reserves, "
              "DR1, slopes down and then becomes flat at the rate paid on reserves. The supply curve, SR, is vertical and stands far enough "
              "to the right to cross DR1 on its flat part, at PR1. When the central bank raises the rate paid on reserves, the flat part "
              "moves up, giving DR2. SR has not moved. It now crosses the higher flat part at PR2, above PR1, and the quantity of reserves "
              "is the same as before.",
              "Axes labeled policy rate and quantity of reserves, a vertical supply curve, and a demand curve that slopes down and then "
              "flattens, with supply crossing the flat part at PR1. Do not accept a crossing on the downward-sloping part: that "
              "shows limited reserves.",
              "The flat part of demand moves up and PR2 is marked above PR1 where the same supply curve crosses it. Do not accept a "
              "higher rate reached by shifting the supply of reserves.", drawn=_reserves()),
        _part("C", "In the short run, how does the change in the policy rate affect real output in Kestria? Explain.",
              "Real output falls. Other short-term interest rates rise along with the policy rate, so borrowing costs more. Firms invest "
              "less and households buy fewer homes and cars on credit. Aggregate demand falls, and output falls with it in the short run.",
              "Says real output falls AND gives the chain: higher interest rates reduce investment or interest-sensitive consumption, "
              "which reduces aggregate demand. “Output falls because rates rose,” without a component of spending, is not enough."),
        _part("D", "After the action, the nominal interest rate on a one-year business loan rises from 6% to 7.5%. Expected inflation is "
                   "4% throughout. Calculate the new expected real interest rate on the loan. Show your work.",
              "Expected real interest rate = nominal rate − expected inflation = 7.5% − 4% = 3.5%.",
              "3.5%, with the subtraction 7.5% − 4% shown. Do not accept 1.5%, the change in the nominal rate, or 2%, the old real rate."),
    ], tips=["Check the first sentence for the word “ample” or “limited.” It decides both the tool and the shape of the graph.",
             "With ample reserves the quantity of reserves need not change at all."]),

    _econ("short-phillips-tavara", SHORT, "Unemployment and Inflation in Tavara", "mac_longrun", 15, stimulus=table(
        "The economy of Tavara this year", ["Measure", "Value"],
        [["Employed", "47.5 million"], ["Unemployed", "2.5 million"], ["Not in labor force", "30 million"],
         ["Natural jobless rate", "6.5%"], ["Actual inflation", "5%"], ["Expected inflation", "3%"]]), parts=[
        _part("A", "Calculate the unemployment rate in Tavara. Show your work.",
              "Labor force = 47.5 million + 2.5 million = 50 million. Unemployment rate = 2.5 million ÷ 50 million × 100 = 5%.",
              "5%, with 2.5 divided by 50 shown. Do not accept 3.1%, which divides by all adults, or 5.3%, which divides by the employed."),
        _part("B", "Draw a correctly labeled graph of Tavara's short-run and long-run Phillips curves. Use the numbers above to label the "
                   "long-run curve and to plot the current state of the economy as point X.",
              "The vertical axis is the inflation rate and the horizontal axis is the unemployment rate. The long-run Phillips curve, "
              "LRPC, is a vertical line at 6.5% unemployment. The short-run curve, SRPC, slopes down and crosses LRPC at 3%, the "
              "expected rate of inflation. Point X lies on SRPC, up and to the left of that crossing, at 5% unemployment and 5% inflation.",
              "Axes labeled inflation rate and unemployment rate, a downward-sloping SRPC, and a vertical LRPC marked 6.5%.",
              "Point X on the SRPC, to the left of the LRPC, at 5% unemployment and 5% inflation. If your answer to part A was wrong, "
              "accept point X plotted at that rate, on the correct side of 6.5%.", drawn=_phillips()),
        _part("C", "Suppose the government and the central bank take no action. In the long run, what will happen to the short-run Phillips "
                   "curve? Explain.",
              "It will shift to the right (upward). Prices have been rising by 5% when people expected 3%, so workers and firms raise the "
              "inflation they expect and build it into the next round of wages and prices. Each unemployment rate then goes with a higher "
              "rate of inflation, and unemployment moves back toward 6.5%.",
              "Says the SRPC shifts right (or up) AND explains it by a rise in expected inflation, or in nominal wages as contracts are "
              "renewed. Do not accept a movement along the curve."),
        _part("D", "Some workers signed contracts at the start of the year with raises equal to expected inflation. Are these workers' real "
                   "wages higher, lower or the same at the end of the year? Explain.",
              "Lower. Their pay rose by 3% while prices rose by 5%, so a year's pay now buys about 2% less than it did before.",
              "Says real wages are lower AND compares the 3% raise with the 5% rise in prices, or says nominal wages rose by less than "
              "the price level."),
    ], tips=["The long-run Phillips curve stands at the natural rate of unemployment, not at the current rate.",
             "People outside the labor force are in the table to be left out of the calculation."]),

    _econ("long-energy-shock", LONG, "An Energy Price Shock", "mac_adas", 30, stimulus=passage(
        "Ostria is in long-run equilibrium when the price of the energy its firms import rises sharply. The rise does not change Ostria's "
        "potential output. Ostria's banks operate with limited reserves, and the required reserve ratio is 10%."), parts=[
        _part("A", "Draw a correctly labeled graph of aggregate demand, short-run aggregate supply and long-run aggregate supply. Show the "
                   "first equilibrium price level and real output, labeled PL1 and Yf. On the same graph, show the short-run effect of the "
                   "rise in energy prices, labeling the new price level PL2 and the new output Y2.",
              "The vertical axis is the price level and the horizontal axis is real GDP. AD slopes down, SRAS1 slopes up and the vertical "
              "LRAS stands at Yf, and all three meet at one point, where the price level is PL1. Higher energy prices raise firms' costs, "
              "so SRAS moves left to SRAS2, shown with an arrow. SRAS2 crosses the unchanged AD curve up and to the left of the first point. "
              "The new price level, PL2, is above PL1, and the new output, Y2, is to the left of Yf.",
              "Axes labeled price level and real GDP (or real output), with a downward-sloping AD, an upward-sloping SRAS and a vertical "
              "LRAS all meeting at one point, marked PL1 and Yf.",
              "SRAS shifts to the left, with PL2 marked above PL1 and Y2 to the left of Yf where the new SRAS crosses the same AD curve. "
              "Do not accept a shift of AD or LRAS.", drawn=_supply_shock()),
        _part("B", "After the change you showed in part A, is Ostria's actual unemployment rate greater than, less than or equal to its "
                   "natural rate?",
              "It is greater than the natural rate, because output is below the full-employment level.",
              "Says the actual rate is greater than the natural rate. No explanation is required."),
        _part("C(i)", "The central bank decides to act against unemployment. Identify the open-market operation it would carry out.",
              "It would buy government bonds.",
              "Says the central bank buys bonds (government securities). “Expansionary policy” alone does not name the operation."),
        _part("C(ii)", "Draw a correctly labeled graph of the money market in Ostria and show the effect of the open-market operation on the "
                       "equilibrium nominal interest rate.",
              "The vertical axis is the nominal interest rate and the horizontal axis is the quantity of money. Money demand, MD, slopes "
              "down. The money supply, MS1, is vertical and crosses MD at the rate i1. When the central bank buys bonds, the money supply "
              "moves right to MS2, shown with an arrow. MS2 crosses MD lower down, at i2, which is below i1.",
              "Axes labeled nominal interest rate and quantity of money, a downward-sloping money demand curve, a vertical money supply "
              "curve, and the first equilibrium rate marked on the axis.",
              "The money supply shifts to the right and the new equilibrium rate is marked below the first. If you wrote that the bank sells "
              "bonds in part C(i), a leftward shift and a higher rate earns this point.", drawn=_money()),
        _part("C(iii)", "What happens to the price of bonds that were issued before the change in the interest rate? Explain.",
              "Their price rises. An old bond keeps paying the fixed interest it was issued with. New bonds now pay less, so buyers "
              "will offer more for the old ones, until the yield on the two is the same.",
              "Says the price rises AND explains it: the old bond's fixed payments are worth more once new bonds pay less, or bond prices "
              "and interest rates move in opposite directions. If your rate rose in part C(ii), a consistent fall in price earns the point."),
        _part("D", "Suppose the central bank buys $6 billion of bonds from commercial banks. Calculate the maximum change in the money supply. "
                   "Show your work.",
              "Money multiplier = 1 ÷ 0.10 = 10. The purchase gives the banks $6 billion of excess reserves, so the largest possible "
              "increase in the money supply is 10 × $6 billion = $60 billion.",
              "$60 billion, with 1 ÷ 0.10 = 10 and 10 × $6 billion shown. Do not accept $54 billion: banks need not hold back 10% of "
              "reserves they received for bonds, since no new deposit was made."),
        _part("E", "Will the open-market operation make the price level higher than, lower than or the same as PL2 in the short run? Explain.",
              "Higher than PL2. The lower interest rate raises investment and spending on goods bought with credit, so aggregate demand "
              "shifts to the right. Along SRAS2, more demand means more output and a price level above PL2.",
              "Says higher AND explains that the lower interest rate raises investment or consumption, which raises aggregate demand. "
              "If your interest rate rose in part C(ii), “lower,” explained consistently, earns this point."),
        _part("F", "Suppose the central bank takes no action after the energy price rise. Explain how Ostria's economy would return to "
                   "full-employment output in the long run.",
              "With output below Yf, unemployment is above its natural rate, and workers competing for jobs accept lower nominal wages when "
              "contracts are renewed. Production costs fall, SRAS moves back to the right, and this goes on until output is Yf again and the "
              "price level has returned to PL1.",
              "Says nominal wages (or other input prices, or expected inflation) fall AND that this shifts SRAS to the right until output "
              "is back at Yf. Do not accept a shift of AD or any government action."),
    ], tips=["A supply shock moves output and the price level in opposite directions, so policy against one makes the other worse.",
             "When one part builds on another, stay consistent. A wrong first step need not cost you the later points."]),
]

# ============================================================================ Microeconomics

WORKERS = [0, 1, 2, 3, 4, 5, 6]
FRAMES = [0, 20, 44, 64, 80, 92, 100]

MICRO = [
    _econ("long-ferry-monopoly", LONG, "The Only Ferry to the Island", "mic_imperfect", 30, stimulus=passage(
        "The city has licensed Brightwell Ferries as the only carrier of passengers to an island. Brightwell charges every "
        "passenger the same price, chooses the number of passengers that maximizes its profit, and earns positive economic profit. "
        "Its marginal cost rises with the number of passengers. Ferry trips have no external costs or benefits."), parts=[
        _part("A(i)", "Draw a correctly labeled graph for Brightwell showing its demand, marginal revenue and marginal cost curves. Label the "
                      "profit-maximizing number of passengers Qm.",
              "The vertical axis is price and cost in dollars, and the horizontal axis is the quantity of passengers. Demand, D, slopes "
              "down. Marginal revenue, MR, starts at the same point on the vertical axis and falls more steeply, so it lies below D. "
              "Marginal cost, MC, slopes up. A dashed line drops from the point where MC crosses MR to Qm on the horizontal axis.",
              "Labeled axes, a downward-sloping demand curve with MR below it, a rising MC, and Qm on the horizontal axis directly below "
              "the point where MR = MC. Do not accept Qm placed where MC crosses demand.", drawn=_ferry(1)),
        _part("A(ii)", "On your graph, label the profit-maximizing price Pm.",
              "From Qm, go straight up past the MR-MC crossing to the demand curve, then left to the vertical axis. That height is Pm.",
              "Pm on the vertical axis, read from the demand curve above Qm. Do not accept the height at which MR and MC cross.", drawn=_ferry(2)),
        _part("A(iii)", "On your graph, draw the average total cost curve and shade the area that represents Brightwell's economic profit.",
              "ATC is U-shaped, MC crosses it at its lowest point, and at Qm it lies below the demand curve. The shaded rectangle has Pm "
              "as its top edge, the value of ATC at Qm (C in the figure) as its bottom edge, the vertical axis on its left and Qm on its right.",
              "An ATC curve that is below demand at Qm, AND a shaded rectangle from zero to Qm between Pm and ATC at Qm. Do not accept a "
              "rectangle whose bottom edge is at the minimum of ATC (unless that is at Qm) or at the MR-MC crossing.", drawn=_ferry(3)),
        _part("A(iv)", "On your graph, label the allocatively efficient number of passengers Qs.",
              "Qs is on the horizontal axis directly below the point where MC crosses the demand curve. It is to the right of Qm.",
              "Qs on the horizontal axis below the intersection of MC and demand, to the right of Qm.", drawn=_ferry(4)),
        _part("B", "At Qm, is the demand for ferry trips elastic, inelastic or unit elastic? Explain.",
              "Elastic. Brightwell chooses the quantity at which MR = MC. Marginal cost is above zero there, so marginal revenue is too. "
              "When marginal revenue is positive, a lower price brings in more total revenue, and that happens only where demand is elastic.",
              "Says elastic AND explains that MR is positive at Qm, or that total revenue would rise if the price fell. Also accept: on the "
              "inelastic part, the firm could raise the price, earn more revenue and carry fewer passengers at lower cost."),
        _part("C", "At Qm Brightwell carries 400 passengers a day at a price of $12, and its average total cost is $9. Calculate its daily "
                   "economic profit. Show your work.",
              "Profit = (price − average total cost) × quantity = ($12 − $9) × 400 = $1,200 a day.",
              "$1,200, with work shown, either ($12 − $9) × 400 or $4,800 − $3,600."),
        _part("D(i)", "The city now charges Brightwell a license fee of $500 a day, whatever the number of passengers. Will the number of "
                      "passengers it chooses to carry increase, decrease or stay the same? Explain.",
              "It will stay the same. The fee is a fixed cost, so it does not change the cost of carrying one more passenger. MC and MR "
              "still cross at 400 passengers, and after paying the fee the firm still makes a profit.",
              "Says the same AND explains that the fee does not change marginal cost (or marginal revenue). “It is a fixed cost” earns the "
              "point only if tied to marginal cost."),
        _part("D(ii)", "Calculate Brightwell's daily economic profit after it pays the fee. Show your work.",
              "$1,200 − $500 = $700 a day.",
              "$700, with the subtraction shown. If your answer to part C was wrong, accept that answer minus $500."),
        _part("E", "Suppose that in place of the fee the city gives Brightwell a small subsidy for each passenger carried. Will deadweight loss "
                   "increase, decrease or stay the same? Explain.",
              "It will decrease. The subsidy lowers Brightwell's marginal cost of carrying a passenger, so MC crosses MR at a larger "
              "quantity. The number of passengers moves from Qm toward Qs, and fewer trips worth more than they cost go untaken.",
              "Says deadweight loss decreases AND explains that the per-passenger subsidy lowers marginal cost (or raises marginal revenue) "
              "and so moves output closer to the efficient quantity."),
        _part("F", "If Brightwell could instead charge each passenger the most that passenger is willing to pay, what would consumer "
                   "surplus be?",
              "Zero. Every passenger pays exactly what the trip is worth to them.",
              "Says consumer surplus is zero. No explanation is required."),
    ], tips=["Quantity first (MR = MC), then go up to the demand curve for the price. The two steps earn separate points.",
             "A fee that does not depend on output changes profit and not output. A per-unit tax or subsidy changes both."]),

    _econ("short-hiring-frames", SHORT, "Hiring at a Frame Shop", "mic_factors", 15, stimulus=_set(
        "Hiring at a frame shop",
        passage("Paloma makes picture frames. Labor is her only variable input. She sells frames in a perfectly competitive market for $5 each and "
                "hires workers in a perfectly competitive labor market for $70 a day."),
        table("Paloma's daily output", ["Workers", "Frames"], [[w, q] for w, q in zip(WORKERS, FRAMES)])), parts=[
        _part("A", "Calculate the marginal product of the third worker. Show your work.",
              "Marginal product of the third worker = 64 − 44 = 20 frames a day.",
              "20 frames, with 64 − 44 shown. Do not accept 21.3, which is the average product of three workers."),
        _part("B", "How many workers should Paloma hire to maximize her profit? Use numbers from the table to explain.",
              "Four. The fourth worker adds 80 − 64 = 16 frames, which sell for 16 × $5 = $80, more than the $70 wage. The fifth adds only "
              "12 frames, worth $60, which is less than the wage. Paloma should hire as long as a worker brings in at least as much as the wage.",
              "Says four workers AND compares the marginal revenue product with the $70 wage, using the numbers for the fourth worker "
              "($80), the fifth worker ($60) or both. "
              "Also accept a comparison of total revenue minus wages, which is largest with four workers: $120, against $110 with three or "
              "five."),
        _part("C", "The price of frames falls. Will Paloma's demand for labor increase, decrease or stay the same?",
              "It will decrease, because each worker's output now sells for less.",
              "Says the demand for labor decreases. No explanation is required. “She hires fewer workers” is accepted; “the wage falls” is not."),
        _part("D", "Return to the price of $5. Draw correctly labeled side-by-side graphs of the labor market and of Paloma's shop. In the "
                   "labor market, show the equilibrium wage and quantity of workers. For the shop, show the wage and the number of workers "
                   "Paloma hires.",
              "Both graphs have the wage on the vertical axis and the quantity of labor on the horizontal axis. In the market graph, labor "
              "demand DL slopes down and labor supply SL slopes up. They cross at a wage of $70, with the market quantity marked L1. The "
              "$70 wage is at the same height in the shop's graph, where it is a horizontal line labeled SL = MFC (marginal factor "
              "cost). The shop's demand for labor, labeled MRP, slopes down and meets that line at 4 workers.",
              "Market graph: axes labeled wage and quantity of labor, a downward-sloping demand, an upward-sloping supply, and the $70 wage "
              "and the market quantity marked at their intersection.",
              "Shop graph: a horizontal labor supply (MFC) line at the same $70 wage, a downward-sloping demand (MRP) curve, and the number "
              "of workers from part B marked below their intersection. Do not accept an upward-sloping supply curve for the shop.", drawn=_hiring()),
    ], tips=["Marginal means the change from one row to the next, not output divided by workers.",
             "One small employer cannot move the wage, so its labor supply is a flat line at the market wage."]),

    _econ("short-fertilizer-lake", SHORT, "Fertilizer and the Lake", "mic_failure", 15, stimulus=passage(
        "Lawn fertilizer is sold in a perfectly competitive market. Rain washes part of every bag into a lake, which costs people who "
        "use the lake $6 for each bag sold. Buyers receive all the benefit of the fertilizer. With no government action 50,000 bags a "
        "month are sold. The efficient quantity is 40,000 bags."), parts=[
        _part("A", "Draw a correctly labeled graph of the fertilizer market. Show the market equilibrium quantity, labeled Qm, and the socially "
                   "optimal quantity, labeled Qs.",
              "The vertical axis is price (or costs and benefits in dollars) and the horizontal axis is the quantity of bags. Demand slopes "
              "down and is also marginal social benefit, so it is labeled D = MSB. Marginal private cost, the supply curve, slopes up and is "
              "labeled S = MPC. Marginal social cost, MSC, is parallel to it and $6 higher. MPC meets demand above Qm, 50,000 bags. MSC meets "
              "demand up and to the left, above Qs, 40,000 bags.",
              "Labeled axes, a downward-sloping demand (MSB) curve, an upward-sloping supply (MPC) curve, and Qm below their intersection.",
              "An MSC curve above MPC, and Qs below the intersection of MSC and demand, to the left of Qm. Do not accept a second demand "
              "curve in place of MSC: the harm comes from outside the trade and is a cost.", drawn=_lake()),
        _part("B", "Explain why the market quantity is not allocatively efficient.",
              "Buyers and sellers do not pay the $6 of harm each bag does to the lake. At 50,000 bags the last bag is worth to its buyer only "
              "what it costs to make, so its full cost to society is $6 more than its value. Every bag beyond 40,000 costs society "
              "more than it is worth.",
              "Explains that at Qm marginal social cost is greater than marginal social benefit. “There is pollution” or “there is a "
              "negative externality,” without the comparison, is not enough. "
              "Also accept: each bag between Qs and Qm costs society more than it is worth, because the harm to the lake is left out of the "
              "price."),
        _part("C", "The government sets a tax per bag that brings about the efficient quantity. Calculate its monthly tax revenue. Show your work.",
              "The tax must equal the external cost, $6 a bag. At the efficient quantity revenue is $6 × 40,000 = $240,000 a month.",
              "$240,000, with $6 × 40,000 shown. Do not accept $300,000: with the tax in place only 40,000 bags are sold."),
        _part("D", "Suppose the demand for fertilizer had been less elastic, with the same supply curve and the same quantity before the tax. "
                   "Would the same tax reduce the quantity sold by more, by less or by the same amount?",
              "By less, because buyers would cut back less when the price rises.",
              "Says by less. No explanation is required."),
    ], tips=["Decide first who bears the outside effect. Harm to others adds a second cost curve; a benefit to others adds a second "
             "benefit curve.",
             "Tax revenue uses the quantity after the tax."]),

    _econ("long-tulip-losses", LONG, "Tulip Growers Take a Loss", "mic_competition", 30, stimulus=passage(
        "Tulips are sold in a perfectly competitive, constant-cost industry in which all growers have the same costs. At the current "
        "market price a typical grower produces tulips but earns negative economic profit in the short run."), parts=[
        _part("A(i)", "Draw correctly labeled side-by-side graphs of the tulip market and a typical grower. In the market, show the equilibrium "
                      "price and quantity, labeled P1 and Q1. For the grower, show its demand curve at the market price.",
              "The market graph has price on the vertical axis and quantity on the horizontal axis. D slopes down, S1 slopes up, and they cross "
              "at P1 and Q1. The grower's graph has price and cost on the vertical axis and the grower's quantity on the horizontal "
              "axis. P1 is at the same height as in the market graph, and the grower's demand is a horizontal line there, labeled P1 = MR = "
              "D.",
              "Labeled axes, a market graph with P1 and Q1 at the crossing of a downward-sloping demand and an upward-sloping supply, AND a "
              "horizontal demand (MR) line for the grower at the same P1.", drawn=_set("Two graphs, to be drawn side by side", _tulip_market(), _tulip_grower(1))),
        _part("A(ii)", "On the grower's graph, draw the marginal cost curve and label the profit-maximizing quantity q1.",
              "MC slopes up as it crosses the horizontal line at P1. The quantity directly below that crossing is q1.",
              "A rising MC curve and q1 on the horizontal axis below the point where MC meets the P1 line.", drawn=_tulip_grower(2)),
        _part("A(iii)", "On the grower's graph, draw average total cost and average variable cost curves that fit the situation described.",
              "ATC and AVC are both U-shaped, ATC lies above AVC, and MC passes through the lowest point of each. At q1, ATC is above the P1 "
              "line and AVC is below it.",
              "At q1, ATC lies above P1 AND AVC lies below P1 (touching P1 is accepted). Do not accept an AVC above P1: that grower would "
              "shut down.", drawn=_tulip_grower(3)),
        _part("A(iv)", "On the grower's graph, shade the area that represents the grower's loss.",
              "The shaded rectangle runs from the vertical axis to q1. Its top edge is the value of ATC at q1 (C in the figure) and its bottom "
              "edge is P1.",
              "A shaded rectangle from zero to q1 between P1 and ATC at q1. The area down to AVC does not earn the point.", drawn=_tulip_grower(4)),
        _part("B", "Explain why the grower keeps producing in the short run although it loses money.",
              "The price is above average variable cost, so sales pay for all the variable cost and part of the fixed cost. If the "
              "grower shut down it would sell nothing and still owe the whole fixed cost, which is a larger loss.",
              "Explains that price is at least as high as AVC (or total revenue covers total variable cost), so the loss from producing is no "
              "greater than the fixed cost it would lose by shutting down."),
        _part("C(i)", "In the long run, will the number of growers increase, decrease or stay the same?",
              "It will decrease, as some growers with losses leave the industry.",
              "Says the number decreases. No explanation is required."),
        _part("C(ii)", "On your market graph, show the effect of the change in part C(i) and label the new equilibrium price P2.",
              "Supply moves left from S1 to S2, with an arrow. S2 crosses the same demand curve at a smaller quantity and at P2, which is above "
              "P1. P2 is level with the lowest point of the grower's ATC curve.",
              "Market supply shifts to the left and P2 is marked above P1 on the same demand curve. If you answered “increase” in part C(i), "
              "a rightward shift with a lower price earns this point.", drawn=_tulip_market(shifted=True)),
        _part("C(iii)", "As the market moves to its new long-run equilibrium, what happens to the quantity produced by a grower that stays in "
                        "business? Explain.",
              "It increases. The grower produces where price equals marginal cost. As the price rises from P1 to P2 the horizontal line meets "
              "the rising MC curve farther to the right, at the output where ATC is lowest.",
              "Says the grower's quantity increases AND explains that the higher price (marginal revenue) equals marginal cost at a larger "
              "output. Do not mix it up with market quantity, which falls. "
              "If your price fell in part C(ii), a smaller output explained consistently earns this point."),
        _part("D(i)", "As the price rises by 15%, the market quantity of tulips demanded falls by 6%. Calculate the absolute value of the price "
                      "elasticity of demand. Show your work.",
              "Elasticity = percentage change in quantity ÷ percentage change in price = 6% ÷ 15% = 0.4.",
              "0.4, with 6 ÷ 15 shown. Accept −0.4. Do not accept 2.5, which is upside down."),
        _part("D(ii)", "Will buyers' total spending on tulips increase, decrease or stay the same as the price rises? Explain.",
              "It will increase. Demand is inelastic, since 0.4 is less than 1. The 15% rise in price outweighs the 6% fall in quantity.",
              "Says total spending increases AND explains that demand is inelastic, or that the price rises by a larger percentage than the "
              "quantity falls. If your answer to part D(i) was above 1, a consistent answer of “decrease” earns the point."),
    ], tips=["A loss with production going on puts P1 between AVC and ATC at q1. Draw the P1 line first and fit the curves around it.",
             "Market quantity and the output of one firm can move in opposite directions. Say which one you mean."]),
]

# ============================================================================ Psychology

PSYCH_NOTE = "This study was invented for practice. The researchers, the people who took part and the results are not real."

AAQ_DIRECTIONS = ("Use the study summary to answer all parts. Write in complete sentences, use the terms of the course, and point to details "
                  "in the summary. The time includes about 10 minutes for reading. No calculator is allowed.")


def _aaq(id, title, skill, stimulus, parts, tips):
    return {"id": id, "kind": "Article Analysis Question", "title": title, "minutes": 25, "skill": skill,
            "directions": AAQ_DIRECTIONS, "stimulus": stimulus, "parts": parts, "tips": tips}


# (gender, age or background row, people) for the 96 participants of the vocabulary study
WORDS_GROUPS = {"Gender": [("Women", 78), ("Men", 17), ("Nonbinary", 1)], "Age": [("18–24", 61), ("25–34", 35)]}
WORDS_MEANS = {"Next day": {"One session": 35.2, "Four sessions": 33.8}, "3 weeks later": {"One session": 17.2, "Four sessions": 21.4}}

PSYCH = [
    _aaq("aaq-clinic-words", "Learning Words for the Clinic", "psy_memory", _set(
        "Learning words for the clinic",
        passage("Nurses often need a few dozen words of a patient's language. The researchers asked whether the same amount of study does more good "
                "when it is spread out. They hypothesized that students who practiced on several days would remember more words weeks later than "
                "students who practiced on a single day.\n\n" + PSYCH_NOTE, "Introduction"),
        passage("The participants were 96 first-year nursing students at one community college in the Midwest. They answered a notice posted "
                "in the nursing building and were paid $30. All were native speakers of English, and none had studied Haitian Creole or French.",
                "Participants"),
        _titled("Participants: table", table("Who took part (96 people)", ["Group", "People"], [[f"{k}: {name}", n] for k, rows in WORDS_GROUPS.items() for name, n in rows])),
        passage("Each participant read and signed a form that described the study, its length and the right to stop at any time without losing "
                "the payment. A computer then assigned 48 people at random to each of two groups. Both groups practiced the same 40 Haitian Creole "
                "words and phrases with the same flash-card program for 40 minutes in all. One group did so in one 40-minute session. The other did "
                "four 10-minute sessions, two or three days apart. Everyone took a typed test the day after the last session and "
                "another three weeks after it. On each test participants saw the 40 English words and typed the translations. An "
                "assistant who did not know who was in which group counted the correct answers. Scores were stored under code numbers.", "Method"),
        _titled("Results: graph", F.stimulus(F.bar_chart("Mean number of words recalled (of 40)", "Test", "Words", list(WORDS_MEANS),
                               [(g, [WORDS_MEANS[t][g] for t in WORDS_MEANS]) for g in ("One session", "Four sessions")],
                               y=(0, 40, 10), show_values=True))),
        passage("On the next-day test the one-session group (M = 35.2, SD = 4.2) and the four-session group (M = 33.8, SD = 4.6) did not differ "
                "significantly (p = .12). Three weeks later the four-session group recalled "
                "more words (M = 21.4, SD = 6.0) than the one-session group (M = 17.2, SD = 5.8), a statistically significant difference "
                "(p < .001). The researchers noted that they had not asked whether participants looked at the words on their own between "
                "the two tests.", "Results and Discussion")), parts=[
        _part("A", "Identify the research method used in this study.",
              "The study is an experiment. The researchers varied the schedule of practice and assigned participants to the two schedules at random.",
              "Says experiment (or experimental method). “A study,” “a memory test” or “random assignment” alone does not name the method."),
        _part("B", "State the operational definition the researchers used for memory of the words.",
              "Memory was defined as the number of the 40 English words for which a participant typed the correct Haitian Creole "
              "translation on a test.",
              "Gives the measure: the number (of 40) of words correctly translated on the typed test. “How well they remembered” is a "
              "concept, not a measure, and does not earn the point."),
        _part("C", "Explain what the standard deviation of 6.0 indicates about the three-week scores of the four-session group.",
              "It indicates how spread out the scores were around the group's mean of 21.4. A typical participant's score was about 6 words "
              "away from that mean, so scores of 15 or 27 would not be unusual, and participants in this group differed a good deal from one another.",
              "Explains that scores in this group typically varied by about 6 words from the mean of 21.4. Do not accept a statement "
              "about the difference between the groups, or “the average was 6.0.”"),
        _part("D", "Identify one ethical guideline that the study describes. Then describe one way the researchers applied it.",
              "They obtained informed consent. Before the study began, each participant read and signed a form that said what the study "
              "involved, how long it would take and that they could stop at any time.",
              "Names a guideline AND the detail that shows it. Accept informed consent (the signed form), the right to withdraw (stopping "
              "without losing the payment) or confidentiality (code numbers). Random assignment and the uninformed scorer are good "
              "design, not ethics."),
        _part("E", "Explain how far the findings can be generalized, using specific evidence about the participants.",
              "They generalize best to young nursing students at similar colleges. All 96 participants were first-year students at one "
              "community college, all were between 18 and 34, and 78 of them were women. The study cannot show "
              "that older people, or people with no reason to learn clinic words, would benefit to the same degree.",
              "States to whom the results do or do not generalize AND supports it with a detail of the sample: one college, nursing students, "
              "ages 18 to 34, 78 of 96 women, native English speakers with no Haitian Creole or French, or volunteers. “The sample was too "
              "small,” with nothing about "
              "who was in it, does not earn the point."),
        _part("F", "Explain how at least one finding supports or refutes the researchers' hypothesis.",
              "The three-week test supports the hypothesis. The group that practiced on four days recalled a mean of 21.4 words, against 17.2 for "
              "the group that practiced on one day, and the difference was statistically significant. Total practice time was the same in both "
              "groups and people were placed in them at random, so the schedule is the likely reason for the difference. This is what "
              "the spacing effect predicts. The next-day scores do not count against the hypothesis, which was about memory weeks later.",
              "Reports a relevant result accurately: after three weeks the four-session group recalled more words than the one-session "
              "group (21.4 against 17.2, or a significant difference in that direction).",
              "Explains how that result bears on the hypothesis: it supports it, because spreading the same 40 minutes over several days went with "
              "better recall weeks later. “It supports the hypothesis,” with no link to spaced practice and later memory, does not earn "
              "this point."),
    ], tips=["Random assignment (who goes into which group) makes a study an experiment. Random selection (who is in the study) is about "
             "generalizing. This study had only the first.",
             "In part F, choose the result that tests the hypothesis. Here that is the later test, not the next-day one."]),

    {"id": "ebq-saving-water", "kind": "Evidence-Based Question", "title": "Saving Water in a Dry Summer", "minutes": 45, "skill": "psy_social",
     "directions": "Read the three sources and answer all parts in complete sentences. Cite the source of each piece of evidence, for example "
                   "“(Source 1)” or “According to Source 1.” Use a different source in part C(i) from the one in part B(i), and a different "
                   "idea from psychology in part C(ii) from the one in part B(ii). The time includes about 15 minutes for reading. No "
                   "calculator is allowed.",
     "stimulus": _set(
         "Saving water in a dry summer",
         passage("Question: What is an effective way for a town to get households to use less water in a dry summer?\n\n"
                 "The three studies below were invented for practice. The researchers, the towns and the results are not real.", "The question"),
         passage("Researchers worked with the water department of a town of 30,000 people. They picked 600 single-family homes and assigned "
                 "200 at random to each of three groups. One group got no letter. The second got a monthly letter with ten tips for saving water. The third "
                 "got the same tips and a chart that set the home's water use beside the average for 100 similar homes nearby. The researchers "
                 "read the meters from June through August and compared them with the same months a year earlier. The comparison group cut its use "
                 "more than either of the others did (p < .01). In the next summer, when no letters were sent, homes in the comparison group "
                 "still used 5% less than at the start.", "Source 1: A field experiment with letters"),
         _titled("Source 1: results", table("Change in water use, June to August", ["Group", "Change"], [["No letter", "−1%"], ["Tips", "−3%"], ["Tips and comparison", "−9%"]])),
         passage("In another town, researchers assigned 240 homes at random to two groups of 120. For three months, homes in the credit group "
                 "had $10 taken off the water bill in any month when they cut their use by at least 10%. The other homes paid the usual bill. "
                 "The researchers also read the meters for three months after the credits had ended. In interviews at the end, many people in the "
                 "credit group said that they had stopped taking shorter showers once there was “nothing in it” for them.",
                 "Source 2: A field experiment with bill credits"),
         _titled("Source 2: results", table("Change in water use from the same months a year earlier", ["Group", "During", "After"], [["Credit", "−12%", "−1%"], ["No credit", "−2%", "−2%"]])),
         passage("Researchers mailed a survey to homes in four towns with watering limits, and 412 adults returned it and allowed the "
                 "researchers to see their water records. People rated from 1 to 7 how worried they were about the drought and how sure they were that "
                 "they could cut their own household's use. The surer people were that they could do it, the more their use had fallen (r = .41, "
                 "p < .001). Worry about the drought was not significantly related to the fall in use (r = .09, p = .07). People who had "
                 "watched a neighbor or a plumber fit a low-flow shower head or repair a leak were surer of themselves (M = 5.4) than people who had "
                 "not (M = 4.1).", "Source 3: A survey of four towns")),
     "parts": [
         _part("A", "Propose a specific and defensible claim, based in psychological science, that answers the question.",
               "A town can lower water use in a dry summer by showing households how their use compares with that of similar homes nearby and by "
               "building their confidence that they know how to cut it.",
               "Makes a claim that answers the question and could be supported with the sources: it names an approach and says it would lower "
               "water use. “Saving water is important” or “towns should do something” does not earn the point, and neither does repeating the question."),
         _part("B(i)", "Support your claim with one specific piece of evidence from one of the sources. Cite the source.",
               "In a field experiment, homes that received tips and a chart comparing them with similar homes used 9% less water than in the summer "
               "before, while homes that received only the tips used 3% less (Source 1).",
               "Gives a specific, accurate finding that is relevant to the claim, with its source cited. A finding with no source, or “Source 1 "
               "shows that letters work,” does not earn the point."),
         _part("B(ii)", "Explain how the evidence in part B(i) supports your claim, using a theory, concept or research finding from "
                        "AP Psychology.",
               "Both groups got the same tips, so the extra drop came from the comparison itself. That fits normative social influence, the tendency to go "
               "along with a group in order to be accepted by it. A household that sees it uses more than the homes around it learns "
               "that it is out of line with its neighbors, and using less brings it back in line. This supports the claim that a town "
               "should show people where they stand, and not only tell them what to do.",
               "Explains, with reasoning, how the evidence supports the claim. Repeating the evidence or the claim is not an explanation.",
               "Applies a specific idea from psychology correctly in that explanation, for example normative social influence, conformity, "
               "social norms or upward social comparison for Source 1; negative or positive reinforcement, extinction or the overjustification "
               "effect for Source 2; self-efficacy or observational learning (modeling) for Source 3. Naming a term without using it does "
               "not earn the point."),
         _part("C(i)", "Support your claim with a second specific piece of evidence, from a different source. Cite the source.",
               "According to Source 3, people who were surer that they could cut their household's water use had cut it by more (r = .41), while worry "
               "about the drought had no significant relationship with the change.",
               "Gives a specific, accurate and relevant finding from a source not used in part B(i), with the source cited."),
         _part("C(ii)", "Explain how the evidence in part C(i) supports your claim, using a theory, concept or research finding from AP Psychology "
                        "that differs from the one in part B(ii).",
               "The belief that one can carry out a particular task is self-efficacy, and people who have more of it try harder and keep at it "
               "longer. People who think they can find a leak or change a shower head are more likely to begin, while "
               "worry alone does not tell anyone what to do. In the survey the more confident people were often those who had watched someone else do the "
               "job, so a town could build confidence with demonstrations. The survey is correlational, so it cannot prove that confidence "
               "caused the savings, but it agrees with the claim that households need to believe they can cut their use.",
               "Explains, with reasoning, how the second piece of evidence supports the claim.",
               "Correctly applies a specific idea from psychology that is different from the one used in part B(ii). The examples listed "
               "there are accepted here too, so long as the idea is new."),
     ], "tips": ["A claim takes a side. If nobody could disagree with your sentence, it is not yet a claim.",
                 "Two of the seven points are for ideas from the course. Name the idea, say what it means, and connect it to the numbers.",
                 "You may use a source that seems to go against you. Source 2 can support a claim that payments work only while they last."]},

    _aaq("aaq-teacher-support", "Who Has a New Teacher's Back?", "psy_health", _set(
        "Support and stress among new teachers",
        passage("The first year of teaching is hard, and new teachers lean on different people to get through it. The researchers hypothesized that "
                "support from colleagues would be more strongly related to lower stress than support from family.\n\n" + PSYCH_NOTE, "Introduction"),
        passage("The researchers wrote to all 530 first-year teachers in the public schools of one state, and 214 completed the survey. They were 22 to 58 "
                "years old (median 25). Of the 214, 158 were women and 56 were men; 131 taught in elementary schools and 83 in middle or high "
                "schools.", "Participants"),
        passage("The survey was given online in November. Its first page explained the purpose of the study and asked for consent, and it said that no "
                "principal or district would see any answers. Names were not collected. Teachers rated twelve statements about support from colleagues "
                "(such as “Someone at my school would cover for me in an emergency”) from 1 to 5, and the ratings were added to give a score from 12 "
                "to 60. Twelve matching statements measured support from family. A ten-item scale of stress in the past month gave a score from "
                "0 to 40. The last page listed a free counseling service for teachers.", "Method"),
        _titled("Results: table", table("Stress by level of colleague support", ["Support", "Teachers", "Stress"], [["Low", 71, 24.7], ["Middle", 72, 21.5], ["High", 71, 18.3]])),
        passage("The table shows the mean stress score of teachers in the lowest, middle and highest third of colleague support. Across all 214 "
                "teachers, colleague support and stress were negatively correlated (r = −.46, p < .001). Family support and stress were not "
                "significantly correlated (r = −.09, p = .19). The researchers wrote that teachers under great stress may also withdraw from the people "
                "they work with.", "Results and Discussion")), parts=[
        _part("A", "Identify the research method used in this study.",
              "It is a correlational study that used a survey. The researchers measured support and stress as they were and did not change either one.",
              "Says correlational study (or correlational survey). “Survey” alone says how the data were collected. Do not accept experiment "
              "or quasi-experiment, since the researchers changed nothing, or case study."),
        _part("B", "State the operational definition the researchers used for support from colleagues.",
              "Support from colleagues was a teacher's total score, from 12 to 60, on twelve statements about help from colleagues, each rated "
              "from 1 to 5.",
              "Gives the measure: the score (12 to 60, or the sum of the ratings) on the twelve statements about colleagues. “How much help they "
              "get at school” does not say how it was measured."),
        _part("C", "Explain what the correlation of −.46 indicates about the relationship between support from colleagues and stress.",
              "The negative sign means that teachers with higher support scores tended to have lower stress scores. The size, .46, "
              "means the relationship is moderate. The tendency is clear, but many teachers do not fit it.",
              "Explains the direction in terms of the two variables: as support from colleagues goes up, stress tends to go down. “A negative "
              "correlation” alone, or “support lowers stress,” does not earn the point."),
        _part("D", "Identify one ethical guideline that the study describes. Then describe one way the researchers applied it.",
              "They protected confidentiality. No names were collected, and teachers were told that no principal or district would see their "
              "answers, so an honest answer about stress could not be used against anyone at work.",
              "Names a guideline AND the detail that shows it. Accept confidentiality or anonymity (no names; principals would not see answers), "
              "informed consent (the first page), or protection from harm (the counseling service on the last page)."),
        _part("E", "Explain how far the findings can be generalized, using specific evidence about the participants.",
              "They may apply to first-year public school teachers in that state, though with some care. Everyone in the sample was in the "
              "first year of teaching in one state, so the results may not hold for experienced teachers or for teachers elsewhere. Also, only 214 of "
              "530 teachers answered, and those with the most stress may have been too busy to reply.",
              "States to whom the results do or do not generalize AND supports it with a detail of the sample: first-year teachers only, one "
              "state, public schools, 214 of 530 replying, or the numbers for gender, age or school level."),
        _part("F", "Explain how at least one finding supports or refutes the researchers' hypothesis.",
              "The two correlations support the hypothesis. Support from colleagues had a moderate negative correlation with stress (r = −.46), and "
              "support from family had a very weak one that was not significant (r = −.09). The first number is much farther from zero, which "
              "is what the researchers expected. The result does not show that help from colleagues causes stress to fall. As "
              "the researchers point out, stress may lead teachers to withdraw from the people they work with.",
              "Reports a relevant result accurately: the correlation with stress is −.46 for colleagues and −.09 for family, or it is "
              "significant for one and not for the other. "
              "One of the two results, reported accurately, is enough for this row.",
              "Explains how that result bears on the hypothesis by comparing the two: the relationship is stronger for colleagues than for family, "
              "as predicted. An answer that says support causes lower stress, or that looks only at colleagues and never at family, does "
              "not earn this point."),
    ], tips=["Read the hypothesis closely. This one compares two relationships, so the evidence has to include both.",
             "A correlation can support a hypothesis about a relationship. It cannot show which variable is the cause."]),
]

# ============================================================================ Human Geography

HUG_DIRECTIONS = "Answer every part in complete sentences. Each part is worth 1 point. No calculator is allowed."


def _hug(id, kind, title, skill, parts, tips, stimulus=None):
    task = {"id": id, "kind": kind, "title": title, "minutes": 25, "skill": skill, "directions": HUG_DIRECTIONS, "parts": parts, "tips": tips}
    if stimulus:
        task["stimulus"] = stimulus
    return task


# Country K: age group, percent of the whole population that is male, and female
PYRAMID = [("80+", 2.8, 5.0), ("70–79", 5.8, 6.8), ("60–69", 6.6, 7.2), ("50–59", 7.6, 7.6), ("40–49", 6.8, 6.6), ("30–39", 5.8, 5.6),
           ("20–29", 5.2, 5.0), ("10–19", 4.4, 4.2), ("0–9", 3.6, 3.4)]


def _pyramid():
    """A population pyramid: male bars run left from the column of ages, female bars run right."""
    left, right, unit, top, step = 126, 174, 14, 24, 18
    bottom = top + step * len(PYRAMID)
    els = [F.text(left - 56, 12, "Male", size="s"), F.text(right + 56, 12, "Female", size="s")]
    for pct in (0, 2, 4, 6, 8):
        for x in (left - pct * unit, right + pct * unit):
            els += [F.segment((x, top - 2), (x, bottom), color="muted", dashed=True), F.text(x, bottom + 10, str(pct), size="xs")]
    for i, (age, male, female) in enumerate(PYRAMID):
        y = top + i * step
        els += [F.rect(left - male * unit, y + 1, male * unit, step - 3, r=0, fill="accent"),
                F.rect(right, y + 1, female * unit, step - 3, r=0, fill="teal"),
                F.text(150, y + step / 2, age, size="xs")]
    els.append(F.text(150, bottom + 26, "Percent of the total population", size="xs"))
    said = "; ".join(f"ages {age}: male {m}, female {f}" for age, m, f in PYRAMID)
    return F.stimulus(F.diagram(els, height=bottom + 36, caption="Population of Country K by age and sex",
                                alt=f"Percent of the total population of Country K, from the oldest group to the youngest. {said}. "
                                    "Drawn as horizontal bars, male to the left and female to the right, with the youngest at the bottom."))


DISTANCE = [1, 5, 10, 15, 20]
DENSITY = {"1960": [16, 10, 4, 1, 0.5], "2020": [10, 8, 6, 5, 3]}
CARROW = [["0–3 miles", 62, 28, 35], ["3–10 miles", 29, 30, 71], ["10–20 miles", 9, 42, 90]]

JOBS = {"Farming": [62, 24, 2], "Industry": [11, 33, 17], "Services": [27, 43, 81]}

HUG = [
    _hug("no-stimulus-devolution", "Free-Response Question 1 (no stimulus)", "Holding a State Together", "hug_governance", [
        _part("A", "Define devolution.",
              "Devolution is the transfer of political power from the central government of a state to governments of regions within it, such as the "
              "Scottish Parliament, which was set up after a referendum in 1997.",
              "Says that power moves from the central (national) government down to regional or local governments. Accept the breaking up of "
              "a state along regional lines. Do not accept “a loss of power” with no direction."),
        _part("B", "Describe ONE way that physical geography can make a region more likely to seek self-rule.",
              "An island or a region behind mountains is cut off from the rest of the state, so its people deal mostly with one another and "
              "keep a separate identity. Bougainville, an island region of Papua New Guinea, voted for independence by a very large majority in 2019.",
              "Links a physical feature (island, mountains, distance, desert) to weaker contact with the center or a separate identity. "
              "Accept a valuable resource found in the region. The feature alone, such as “mountains,” does not earn the point."),
        _part("C", "Explain how uneven economic development within a state can lead to demands for autonomy.",
              "People in a rich region may feel that they pay more in taxes than they get back and would do better if they kept the money. That "
              "complaint has been common among supporters of independence for Catalonia, in Spain. A poor region may also want autonomy if its "
              "people believe that the central government spends its money elsewhere.",
              "Explains a cause: a wealthier region resents paying for others, OR a poorer region feels neglected or exploited, and so "
              "its people want control of their own money or resources. “Some regions are richer” is a description and does not earn the point."),
        _part("D", "Explain how a federal system of government can reduce the pressure for a region to separate.",
              "In a federal state the regions have powers of their own that the constitution protects. A group that is a minority in the country "
              "but a majority in its region can run its own schools or use its own language in government, so it has less to gain by "
              "leaving. Belgium changed step by step from a unitary to a federal state between 1970 and 1993 as Dutch speakers and French "
              "speakers disagreed.",
              "Explains that federalism gives regions power over matters they care about (language, schools, taxes), which meets part of the "
              "demand for self-rule. A definition of federalism with no link to separation does not earn the point."),
        _part("E", "Describe ONE centripetal force that a national government can use to unite people of different ethnic groups.",
              "The government can use one school curriculum and a shared official language, so that children in every region learn the same "
              "national history and can speak to one another.",
              "Describes a unifying force and how it works, for example a shared language or curriculum, national service, a national team or "
              "holiday, or roads and railroads that join the regions. A force that divides people does not earn the point."),
        _part("F", "Explain ONE way that joining a supranational organization limits the sovereignty of a member state.",
              "A member agrees to follow decisions made by the group. Countries that use the euro cannot set their own interest rates, because "
              "the European Central Bank sets them for the whole euro area. A government that wants lower rates to fight a recession at home "
              "cannot order them.",
              "Explains a power that a member gives up or shares (trade policy, currency, border rules, courts) and why that limits its own "
              "choices. Naming an organization, or giving a benefit of membership, does not earn the point."),
        _part("G", "A movement for independence may have strong support at the regional scale. Explain why it can still fail to win "
                   "recognition at the global scale.",
              "Recognition is a decision of other states, and many have separatist movements of their own. If they accept a new state against the "
              "wishes of its former government, they encourage the movements at home and may damage their relations with that government. So a "
              "vote that is clear inside the region may change little in how other states act.",
              "Explains why other states or international organizations hold back (fear for their own borders, respect for the existing state's "
              "sovereignty, ties with its government) AND sets this against support inside the region."),
    ], tips=["Match the verb. “Define” and “describe” can be answered in a sentence or two. “Explain” needs a because.",
             "Use one good example and connect it to the point. A list of place names earns nothing."]),

    _hug("one-stimulus-aging", "Free-Response Question 2 (one stimulus)", "An Aging Country", "hug_population", stimulus=_pyramid(), parts=[
        _part("A", "Identify the stage of the demographic transition model that best fits the country shown.",
              "Country K is in stage 4 of the demographic transition model, or in stage 5 where a fifth stage is used.",
              "Says stage 4 or stage 5. Do not accept stages 1 to 3, which have high or falling birth rates and a wide base."),
        _part("B", "Using the figure, describe ONE feature that shows that the population is aging.",
              "The base is narrow. People aged 0 to 9 are about 7% of the population, while people aged 50 to 59 are about 15%, and each age group "
              "under 50 is smaller than the one just above it.",
              "Describes a feature of the figure: a base narrower than the middle, large bars for people over 60 (about 34% of the "
              "population), or young groups smaller than middle-aged ones. “There are many old people,” with nothing from the figure, "
              "does not earn the point."),
        _part("C", "Explain ONE social or economic change that lowers birth rates in countries like this one.",
              "More women finish higher education and work for pay. Many of them marry and have a first child later, and time away from work costs a "
              "family more income than it once did, so couples have fewer children.",
              "Names a change (women's education and work, the cost of raising children, city living, access to contraception, later marriage) AND "
              "explains how it leads to fewer births."),
        _part("D", "Explain how the age structure shown could create a problem for the country's government.",
              "The large groups now between 50 and 69 will draw pensions and need more health care, while the smaller groups behind them will be "
              "the ones paying taxes. With fewer workers for each retired person, the government must raise taxes, cut benefits or borrow.",
              "Links a larger share of older people or a smaller share of workers (a higher old-age dependency ratio) to a cost for government: "
              "pensions, health care, lower tax revenue or a labor shortage."),
        _part("E", "Describe ONE policy that a government can use to encourage people to have more children.",
              "A government can give money to families with children. Hungary, for example, has offered tax exemptions to mothers of several "
              "children and help with housing loans.",
              "Describes a pronatalist policy: payments or tax breaks for each child, paid parental leave, low-cost child care or help with "
              "housing. “A pronatalist policy,” with no description, does not earn the point."),
        _part("F", "Explain how the arrival of a large number of labor migrants would change the shape of the figure.",
              "People who move for work are mostly of working age, and new migrants are most often in their twenties, so the bars for ages "
              "20 to 39 would grow "
              "most. That would raise the share of people of "
              "working age and lower the share over 60. If some of the migrants had children in the country, the base would widen a "
              "little later.",
              "Says that bars for working-age adults, above all young ones (roughly 20 to 39), would grow AND gives the reason: labor "
              "migrants are mostly of working age. "
              "“The pyramid would get bigger” does not earn the point."),
        _part("G", "The figure shows the country at the national scale. Explain why a pyramid of a remote farming region in the same country "
                   "would probably look different.",
              "Young adults tend to leave remote farming areas for school and jobs in cities. The region would have even shorter bars for ages 20 to 39 "
              "than the country has, and because those adults have their children elsewhere, a narrower base and a larger share of old people. The "
              "national figure is an average that hides this.",
              "Explains a process that works differently at the regional scale (young adults leaving for cities) AND its effect on the regional "
              "pyramid (fewer young adults or children, more older people)."),
    ], tips=["When a part says “using the figure,” quote an age group or a number from it.",
             "For a question about scale, say what the national picture shows, what the local one would show, and why they differ."]),

    _hug("two-stimuli-carrow", "Free-Response Question 3 (two stimuli)", "How a City Spread Out", "hug_urban", stimulus=_set(
        "The metropolitan area of Carrow, an invented city in the United States",
        F.stimulus(F.line_graph("Population density by distance from the center", "Miles from the center", "Thousands per sq. mile",
                                (0, 20, 5), (0, 16, 2), [(year, list(zip(DISTANCE, vals))) for year, vals in DENSITY.items()])),
        table("Where the jobs are, and how workers get there. The first two columns give the percent of the area's jobs found in each zone; the last "
              "gives the percent of the zone's workers who drove to work in 2020.", ["Zone", "1960", "2020", "Drove"], CARROW)), parts=[
        _part("A", "Using the graph, describe how the pattern of population density changed between 1960 and 2020.",
              "The curve became flatter. Density one mile from the center fell from 16,000 to 10,000 people per square mile, while density 15 "
              "miles out rose from 1,000 to 5,000.",
              "Describes the change across space: lower density near the center AND higher density farther out, or a density curve that falls "
              "less steeply. Do not accept “density fell” or “density rose” for the whole area."),
        _part("B", "Using the table, describe ONE change in the location of jobs between 1960 and 2020.",
              "The share of jobs within 3 miles of the center dropped from 62% to 28%, and the share 10 to 20 miles out grew from 9% to 42%, so the "
              "outer zone now has more jobs than any other.",
              "Describes a change with a zone and its direction, for example the center's share falling from 62% to 28% or the outer "
              "zone's rising from 9% to 42%."),
        _part("C", "Explain how the growth of edge cities could account for the change in jobs in the zone 10 to 20 miles from the center.",
              "An edge city is a cluster of offices, stores and entertainment that grows up outside the old downtown, often where highways meet. Firms that "
              "once needed a downtown address can find cheaper land and plenty of parking there, close to workers who already live in the suburbs. As such "
              "clusters formed, jobs moved to or began in the outer zone.",
              "Connects a feature of edge cities (offices and stores clustered near suburban highways, cheaper land, nearness to suburban workers) "
              "to more jobs in the outer zone. A definition alone does not earn the point."),
        _part("D", "Explain how a change in transportation helped bring about the pattern of density shown for 2020.",
              "Once most families owned cars and highways ran from the suburbs to the center, a person could live 15 miles out and still "
              "reach work in a reasonable time. Land farther out was cheaper, so many households moved there and density rose at the edge.",
              "Names a change (car ownership, highways, commuter rail) AND explains that it let people live farther from work or the center."),
        _part("E", "Explain ONE environmental effect of the way people travel to work in the outer zone.",
              "In the outer zone 90% of workers drive. That many daily car trips burn a great deal of fuel, which adds to air pollution and "
              "carbon dioxide emissions.",
              "Links heavy use of cars to an environmental effect: air pollution, greenhouse gas emissions, or paved roads and parking lots that "
              "increase runoff or take up habitat."),
        _part("F", "Carrow is thinking about an urban growth boundary. Explain ONE possible drawback of this policy for people who live in "
                   "the area.",
              "A growth boundary limits the land on which houses can be built. If the population keeps growing and more homes are not built inside the "
              "line, buyers compete for the same land and prices and rents may rise. Families with low incomes would be hurt the most.",
              "Explains a drawback and its cause: less land for building can raise housing costs, crowding may grow inside the line, or owners "
              "outside it lose the chance to develop. A benefit, such as saving farmland, does not earn the point."),
        _part("G", "Explain why ONE average density for the whole metropolitan area would be a poor guide for planning bus service at the "
                   "neighborhood scale.",
              "The average mixes the crowded center with the thinly settled edge, so it describes few real neighborhoods. A bus route needs enough "
              "riders within walking distance of each stop. A planner who used the average could send too few buses to the center, where density "
              "is about 10,000 people per square mile, and too many to an area with 3,000.",
              "Explains that one figure for the whole area hides differences between neighborhoods AND says how this matters for bus service, "
              "for example where there would be enough riders."),
    ], tips=["With two sources, check which one each part names. Quoting the wrong one costs the point.",
             "Percentages of jobs are shares. The center can lose share without losing jobs, so say “share.”"]),

    _hug("two-stimuli-development", "Free-Response Question 3 (two stimuli)", "Three Paths of Development", "hug_development", stimulus=_set(
        "Three invented countries",
        F.stimulus(F.bar_chart("Employment by sector (% of workers)", "Country", "Percent", ["A", "B", "C"], list(JOBS.items()),
                               y=(0, 100, 20), show_values=True)),
        table("Income is gross national income per person in U.S. dollars, adjusted for prices. GII is the Gender Inequality Index, which runs from 0 "
              "(women and men fare equally) to 1. TFR is the total fertility rate.", ["", "A", "B", "C"],
              [["Income", "2,900", "14,800", "61,500"], ["GII", "0.56", "0.31", "0.05"], ["TFR", "4.4", "2.0", "1.5"],
               ["Exports", "Coffee", "Clothes", "Software"]])), parts=[
        _part("A", "Using the bar chart, compare the employment structure of Country A with that of Country C.",
              "In Country A most workers are in farming (62%), and 27% are in services. In Country C it is the other way around: 81% work "
              "in services and only 2% in farming.",
              "States a difference that covers both countries, for example 62% in farming in A against 2% in C, or 27% in services against 81%. "
              "A statement about only one country does not earn the point."),
        _part("B", "Using the table, describe the relationship between income and gender inequality in the three countries.",
              "The higher the income, the lower the gender inequality. Income rises from $2,900 in A to $61,500 in C, and the index falls from 0.56 "
              "to 0.05.",
              "Says that gender inequality is lower where income is higher (an inverse relationship). Do not accept the reverse, which comes from "
              "reading a high GII as a good result."),
        _part("C", "Explain how more years of schooling for girls could change the total fertility rate in Country A.",
              "The rate would probably fall. Girls who stay in school tend to marry later and have more chance of paid work, and they know more about "
              "family planning. They start having children later and choose to have fewer.",
              "Says fertility would fall AND gives a link: later marriage, paid work that makes time more costly, or more knowledge and use of family "
              "planning."),
        _part("D", "Explain ONE risk that Country A faces because it depends on coffee for its exports.",
              "The world price of coffee can drop for reasons that Country A does not control, such as a big harvest elsewhere. With few other exports, "
              "a drop in price would cut the income of farmers and the money the country has to pay for imports, all at once.",
              "Explains a risk of depending on one primary commodity: price swings, crop disease or bad weather, or low value added at home, AND its "
              "effect on the country's income or development."),
        _part("E", "Country B has set up export processing zones. Explain how such a zone attracts foreign companies.",
              "Inside the zone a company can bring in cloth and machines without paying tariffs and often pays lower taxes. That "
              "cuts the cost of making clothes for export, so a foreign company can earn more there than at home, above all if wages are also low.",
              "Names a feature of the zones (no tariffs on inputs, low taxes, fewer rules, good port links) AND explains that it lowers "
              "the company's costs or raises its profit."),
        _part("F", "Explain ONE limitation of using Rostow's model to predict that Country A will come to resemble Country C.",
              "Rostow based his stages on the history of countries that industrialized early, and he assumed that every country would follow the same "
              "path. Country A starts in a different position. It must compete with countries that are already rich, and it sells a "
              "raw product whose price is set on world markets. It could stay where it is or take another route.",
              "Gives a limitation of the model (one path for all, based on Western countries, ignores colonial history or unequal trade, no "
              "steps backward) AND ties it to Country A or to poorer countries today. A list of the stages does not earn the point."),
        _part("G", "National income per person in Country B has risen. Explain why the change may look different at the scale of regions within "
                   "the country.",
              "The new factories are likely to be near ports, where clothing can be shipped cheaply. Jobs and wages grow there, while a farming region "
              "inland may gain little and may lose its young workers to the coast. The national average would rise even if incomes inland "
              "did not.",
              "Explains that growth is concentrated in some regions (ports, zones, the capital, the core) and not in others AND notes that the "
              "national average hides the difference."),
    ], tips=["“Compare” needs both places in the same answer.",
             "Check which way an index runs before you use it. On the GII, 0 is the best score."]),
]

ITEMS = {"apmacro": MACRO, "apmicro": MICRO, "appsych": PSYCH, "aphug": HUG}
