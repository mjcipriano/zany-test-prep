"""AP U.S. Government by topic (v3.21): the sets are well formed and quote their texts word for
word, the right answer cannot be picked by its length, and every computed question is worked out
again from what is printed, without the generator's own numbers."""
from __future__ import annotations

import random
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import topics_apgov as A  # noqa: E402
from content_gen import topics_apgov_data as D  # noqa: E402
from content_gen import topics_apgov_sources as S  # noqa: E402
from content_gen.ap_core import retrying  # noqa: E402

SETS = A.SETS["apgov"] + S.SETS["apgov"]
FAMILIES = {f"family:{fn.__name__}" for _, fn, _ in D.COURSE["apgov"]}
DRAWS = 150
# words quoted beside a text that come from another document or are a title, not from the text itself
ELSEWHERE = {
    "to divide the legislature into different branches", "different modes of election", "permanency in office", "the equal protection of the laws",
    "the Assistance of Counsel", "separate but equal", "liberty", "speech", "Vote No on the School Tax.",
}


def right(q):
    return next(c["text"] for c in q["choices"] if c["id"] == q["correct_choice"])


def number(s):
    return float(str(s).replace(",", "").replace("$", "").replace("%", "").split()[0])


class SetTests(unittest.TestCase):
    def rows(self):
        for s in SETS:
            for q in s["questions"]:
                yield s, q

    def test_three_wrong_options_each_with_a_note(self):
        for s, (skill, sub, prompt, answer, wrong, why) in self.rows():
            with self.subTest(set=s["id"], prompt=prompt[:40]):
                options = [answer, *(w for w, _ in wrong)]
                self.assertEqual(len(wrong), 3)
                self.assertEqual(len({o.lower() for o in options}), 4)
                self.assertTrue(all(len(n.split()) >= 4 for _, n in wrong))
                self.assertEqual(len({n for _, n in wrong}), 3)
                self.assertGreater(len(why.split()), 9)

    def test_ids_begin_with_a_topic(self):
        self.assertEqual(len({s["id"] for s in SETS}), len(SETS))
        for s in A.SETS["apgov"]:
            self.assertRegex(s["id"], r"^[1-5]-\d{1,2}-[a-z]")

    def test_quotations_are_in_the_text(self):
        plain = lambda t: re.sub(r"[^a-z0-9]+", " ", t.lower().replace("’", "'")).strip()
        other = {plain(e) for e in ELSEWHERE}
        for s, (_, _, prompt, answer, wrong, why) in self.rows():
            if not s["source"]:
                continue
            source = plain(s["source"]["text"] + " " + s["source"]["title"])
            for text in (prompt, why, *(n for _, n in wrong)):
                for quote in re.findall(r"“([^”]+)”", text):
                    q = plain(quote)
                    if len(q.split()) < 4 or q in other:
                        continue
                    for part in quote.split("..."):
                        with self.subTest(set=s["id"], quote=quote):
                            self.assertIn(plain(part), source)

    def test_length_does_not_give_the_answer_away(self):
        for name, group in (("alone", A.SETS["apgov"]), ("on a text", S.SETS["apgov"])):
            qs = [q for s in group for q in s["questions"]]
            longest = sum(len(q[3]) > max(len(w) for w, _ in q[4]) for q in qs) / len(qs)
            shortest = sum(len(q[3]) < min(len(w) for w, _ in q[4]) for q in qs) / len(qs)
            with self.subTest(group=name):
                self.assertLessEqual(longest, 0.33)
                self.assertLessEqual(shortest, 0.33)


class Item:
    def __init__(self, q):
        self.q, self.p = q, q["prompt"]
        self.options = [c["text"] for c in q["choices"]]
        stim = q["stimulus"]
        self.table = stim.get("table")
        self.figure = stim.get("figure")
        if self.table:
            self.heads = self.table["headers"]
            self.rows = {r[0]: r[1:] for r in self.table["rows"]}
            self.caption = self.table["caption"]
        else:
            self.caption = self.figure["caption"]

    def col(self, i):
        return {k: number(r[i]) for k, r in self.rows.items()}

    def bars(self):
        """{series: {category: value}} from the description that a screen reader gets."""
        out = {}
        for part in self.figure["alt"].split(" These are")[0].rstrip(".").split("; "):
            cat, values = part.split(": ", 1)
            for v in values.split(", "):
                name, x = v.rsplit(" ", 1)
                out.setdefault(name, {})[cat] = float(x)
        return out

    def lines(self):
        return {name: [(float(a), float(b)) for a, b in re.findall(r"\((\d+), (\d+)\)", pts)]
                for name, pts in re.findall(r"(Newspapers|Social media): ((?:\(\d+, \d+\)(?:, )?)+)", self.figure["alt"])}

    def trend(self):
        (x0, y0, x1, y1) = map(float, re.search(r"Trend runs from \((\d+), (\d+)\) to \((\d+), (\d+)\)", self.figure["alt"]).groups())
        return lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0), lambda y: x0 + (x1 - x0) * (y - y0) / (y1 - y0)


def best(d, how=max):
    top = how(d.values())
    assert list(d.values()).count(top) == 1, d
    return next(k for k, v in d.items() if v == top)


def solve(i):
    """The right option, or a test for it, worked out from the printed question."""
    p = i.p
    if i.caption.startswith("National spending"):
        year = re.findall(r"Year \d+", p)
        c = {h.replace("Yr", "Year"): {k: number(r[j]) for k, r in i.rows.items()} for j, h in enumerate(i.heads[1:])}
        if "must fund again every year" in p:
            return f"${c[year[0]]['Discretionary']:,.0f} billion"
        if "as a share of all" in p:
            a, b = (100 * c[y]["Discretionary"] / sum(c[y].values()) for y in year)
            return f"It {'fell' if b < a else 'rose'} from about {round(a)}% to about {round(b)}%"
        revenue = number(re.search(r"takes in \$([\d,]+)", p)[1])
        return f"${sum(c[year[0]].values()) - revenue:,.0f} billion"
    if i.caption.startswith("Members voting yes"):
        gap = {k: abs(number(r[0]) - number(r[1])) for k, r in i.rows.items()}
        same = [k for k, r in i.rows.items() if (number(r[0]) > 50) == (number(r[1]) > 50)]
        assert len(same) == 1 and min(map(number, i.rows[same[0]])) > 50, i.rows      # one bill with most of both parties for it
        return "Bill " + best(gap, max) if "bipartisan" not in p else "Bill " + same[0]
    if i.caption.startswith("Yes votes in the House"):
        blue, gold = (int(re.search(rf"{n} (?:has )?(\d+)", i.caption)[1]) for n in ("Blue Party has", "Gold Party"))
        assert blue + gold == 435 and blue >= 218
        ok = []
        for k, (b, g) in i.rows.items():
            b, g = int(b), int(g)
            assert b <= blue and g <= gold
            if b < 218 <= b + g:
                ok.append(k)
        assert len(ok) == 1
        return "Bill " + ok[0]
    if i.caption.startswith("Average voting score"):
        b = i.bars()
        years = list(b["Blue"])
        gap = [b["Gold"][y] - b["Blue"][y] for y in years]
        assert min(gap) > 0
        return best({f"From {years[j]} to {years[j + 1]}": gap[j + 1] - gap[j] for j in range(4)})
    if i.caption.startswith("An election for"):
        seats = int(re.search(r"for (\d+) seats", i.caption)[1])
        votes, won = i.col(0), i.col(1)
        assert sum(votes.values()) == 100 and sum(won.values()) == seats and min(won.values()) >= 0, i.rows
        if "in proportion to votes" in p:
            return f"{votes[re.search(r'would Party (.) have', p)[1]] * seats / 100:.0f}"
        if "gain the most seats" in p:
            return "Party " + best({k: votes[k] * seats / 100 - won[k] for k in votes})
        k = re.search(r"about Party (.) does", p)[1]
        share = 100 * won[k] / seats
        return (f"Party {k} is {'helped' if share > votes[k] else 'hurt'} by the winner-take-all rule, because its {votes[k]:.0f}% of the votes "
                f"brought {round(share)}% of the seats")
    if "government should provide more services" in i.caption.lower():
        if i.figure:
            groups = i.bars().values()
            drift = [max(g.values()) - min(g.values()) for g in groups]
            spread = [max(g[a] for g in groups) - min(g[a] for g in groups) for a in ("At 25", "At 40", "At 55")]
            assert (min(drift) > 9 and max(spread) < 5) or (max(drift) < 4 and min(spread) > 15), (drift, spread)
            return ("The pattern is a life cycle effect, because every group changed in the same way as it grew older" if min(drift) > 9 else
                    "The pattern is a generational effect, because each group kept its own view as it grew older")
        if "?" in [x for r in i.rows.values() for x in r]:
            steps = {int(r[1]) - int(r[2]) for r in i.rows.values() if r[2] != "?"}
            assert len(steps) == 1
            row = next(r for r in i.rows.values() if r[2] == "?")
            return f"{int(row[1]) - steps.pop()}%"
        born, to = re.search(r"born in the (\d+s) between the ages of 25 and (\d+)", p).groups()
        row = i.rows[born]
        ch = int(row[{"40": 1, "55": 2}[to]]) - int(row[0])
        return f"It {'rose' if ch > 0 else 'fell'} by {abs(ch)} point{'s' * (abs(ch) != 1)}"
    if i.caption.startswith("Four polls"):
        return "Poll " + next(k for k, r in i.rows.items() if "random" in r[0])
    if i.caption.startswith("Adults on four bills"):
        assert all(int(r[1]) < int(r[0]) for r in i.rows.values())
        return best({k: int(r[1]) for k, r in i.rows.items()})
    if i.caption.startswith("A random sample of adults"):
        a, b, u, m = (number(i.rows[k][0].lstrip("±")) for k in ("Support", "Oppose", "Not sure", "Margin"))
        assert a + b + u == 100 and u >= 3
        return ("More than half of adults support the plan" if a - m > 50 else "More than half of adults oppose the plan" if b - m > 50 else
                "The poll cannot say whether supporters or opponents are ahead" if abs(a - b) <= 2 * m else
                "Supporters outnumber opponents, but they may not be a majority" if a > b else None)
    if i.caption.startswith("People who trust"):
        pair = {k: (int(r[0]), int(r[1])) for k, r in i.rows.items()}
        if "depends most" in p or "depends least" in p:
            return best({k: abs(a - b) for k, (a, b) in pair.items()}, max if "depends most" in p else min)
        return best({k: min(v) for k, v in pair.items()})
    if i.caption.startswith("Adults who often get"):
        s = i.lines()
        ahead = [b > a for (_, a), (_, b) in zip(s["Newspapers"], s["Social media"])]
        assert ahead == sorted(ahead) and not ahead[0] and ahead[-1]
        k = ahead.index(True)
        x = [int(v) for v, _ in s["Newspapers"]]
        return f"Between {x[k - 1]} and {x[k]}"
    if i.caption.startswith("Six midterm elections: "):
        return str(sum(r[1].startswith("lost") for r in i.rows.values()))
    if i.caption.startswith("Six midterm elections"):
        loss, approval = i.trend()
        if m := re.search(r"approval stands at (\d+)%", p):
            return f"About {loss(int(m[1])):.0f}"
        have = int(re.search(r"now has (\d+) of the 435", p)[1])
        return f"About {approval(have - 218):.0f}%"
    if i.caption.startswith("Two candidates for the Senate"):
        money = {n: [int(r[j]) for r in i.rows.values()] for j, n in enumerate(i.heads[1:])}
        if m := re.search(r"did (.+)'s own campaign receive", p):
            return f"${sum(money[m[1]][:3])} million"
        if m := re.search(r"^(\w+ \w+) received ([\d,]+) votes", p):
            return f"${sum(money[m[1]]) * 1e6 / number(m[2]):.2f}"
        own = best({k: sum(v[:3]) for k, v in money.items()})
        every = best({k: sum(v) for k, v in money.items()})
        return f"{own} on both counts" if own == every else f"{own} in campaign money, {every} in all money"
    raise AssertionError(f"no rule for: {i.caption} / {p}")


class KeyTests(unittest.TestCase):
    def test_every_key_can_be_worked_out_from_the_question(self):
        for skill, fn, _ in D.COURSE["apgov"]:
            for tier in ("easy", "medium", "hard"):
                draw = retrying(fn)
                seen = set()
                for n in range(DRAWS):
                    q = draw(random.Random(f"{fn.__name__}{tier}{n}"), tier)
                    i = Item(q)
                    want = solve(i)
                    with self.subTest(family=fn.__name__, tier=tier, n=n):
                        self.assertEqual(want, right(q), q)
                        self.assertEqual(i.options.count(want), 1)
                        self.assertEqual(len(set(i.options)), 4)
                    seen.add(right(q))
                self.assertGreater(len(seen), 1, f"{fn.__name__} {tier}: the answer is always the same")


if __name__ == "__main__":
    unittest.main()
