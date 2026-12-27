#!/usr/bin/env python3
"""The graph families of AP Statistics (content_gen/stats_figures.py).

    python3 tools/audit/stats_figures.py stress [--draws 300] [--family NAME]
    python3 tools/audit/stats_figures.py fixture      # writes test/fixtures/stats_figures.json
    python3 tools/audit/stats_figures.py show NAME [tier] [seed]

The commands and the table that ``stress`` prints are those of
``tools/audit/physics_figures.py``, whose stress test, fixture writer and
viewer this script calls with its own families and its own second computation.

The second computation (``Check``) works each answer out again **from the
figure's own data and the numbers in the prompt**, by another route than the
family's code: the data behind a histogram or dot plot are written out value
by value and summarized with the ``statistics`` module; a statement about two
box plots is tried on explicit data sets that have those five-number
summaries; areas under a normal curve come from the error function, not from
the 68–95–99.7 table; correlations and least-squares lines come from numpy;
the stray point of a scatterplot is found from a median-of-slopes line. It
calls nothing in ``stats_figures`` except the list of families.
"""
from __future__ import annotations

import math
import re
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from audit import physics_figures as P  # noqa: E402
from content_gen import registry, stats_figures  # noqa: E402

FIXTURE = ROOT / "test" / "fixtures" / "stats_figures.json"
NUM = P._NUM
expect, same, only, grab, nums, right_of, fig_of = P.expect, P.same, P.only, P.grab, P.nums, P.right_of, P.fig_of


def families():
    return {registry.family_name(fn): fn for fn in stats_figures.FIGURE_FAMILIES}


def _halves(data):
    d = sorted(data)
    n = len(d)
    return d[:n // 2], d[(n + 1) // 2:]


def _phi(z):
    return 50 * (1 + math.erf(z / math.sqrt(2)))


class Check:
    # ------------------------------------------------------------------ histograms
    def sf_histogram(self, body, tier):
        h = fig_of(body)["histogram"]
        edges, counts = h["edges"], h["counts"]
        prompt = body["prompt"]
        data = [i for i, c in enumerate(counts) for _ in range(c)]       # each value, as the number of its bar
        n = len(data)
        expect(f" {n} " in prompt, body, f"the prompt does not give the total {n}")
        if "shape" in prompt:
            lo, hi = min(counts), max(counts)
            peaks = [i for i, c in enumerate(counts) if (i == 0 or c > counts[i - 1]) and (i == len(counts) - 1 or c >= counts[i + 1])]
            mean = statistics.fmean(data)
            sd = statistics.pstdev(data)
            skew = sum((v - mean) ** 3 for v in data) / n / sd ** 3
            if hi - lo <= 1:
                shape = "Roughly uniform"
            elif len(peaks) >= 2 and min(counts[peaks[0]:peaks[-1] + 1]) <= 0.5 * min(counts[peaks[0]], counts[peaks[-1]]):
                shape = "Bimodal"
            elif skew > 0.35:
                shape = "Skewed to the right"
            elif skew < -0.35:
                shape = "Skewed to the left"
            else:
                shape = "Roughly symmetric"
            expect(right_of(body).startswith(shape), body, f"shape: recomputed {shape}")
            return
        m = re.search(r"Which interval contains the (median|first quartile|third quartile)", prompt)
        if m:
            low, high = _halves(data)
            part = {"median": data, "first quartile": low, "third quartile": high}[m.group(1)]
            a, b = statistics.median_low(part), statistics.median_high(part)
            expect(a == b, body, "the value asked for lies between two bars")
            only(body, lambda t: t.startswith(f"{edges[a]} to {edges[a + 1]} "), f"interval {edges[a]} to {edges[a + 1]}")
            return
        both = re.search(rf"at least ({NUM}) \S+ but less than ({NUM})", prompt)
        if both:
            a, b = float(both.group(1)), float(both.group(2))
        elif "at least" in prompt:
            a, b = grab(rf"of at least ({NUM})", prompt), math.inf
        else:
            a, b = -math.inf, grab(rf"of less than ({NUM})", prompt)
        k = sum(c for e, c in zip(edges, counts) if a <= e < b)
        same(body, 100 * k / n if prompt.count("What percent") else k, what="share of the bars")

    # ------------------------------------------------------------------ dot plots
    @staticmethod
    def _dots(body):
        return sorted(v for v, c in fig_of(body)["dots"]["values"] for _ in range(int(c)))

    def sf_dotplot(self, body, tier):
        data, prompt = self._dots(body), body["prompt"]
        low, high = _halves(data)
        q1, q3 = statistics.median(low), statistics.median(high)
        expect(f" {len(data)} " in prompt, body, "the prompt gives another number of dots")
        if "median?" in prompt:
            same(body, statistics.median(data), what="median")
        elif "range of the data" in prompt:
            same(body, max(data) - min(data), what="range")
        elif "mean?" in prompt:
            same(body, statistics.fmean(data), what="mean")
        elif "interquartile range" in prompt:
            same(body, q3 - q1, what="IQR")
        elif "high side" in prompt:
            same(body, q3 + 1.5 * (q3 - q1), what="upper fence")
        else:
            expect("low side" in prompt, body, "unknown dot plot question")
            same(body, q1 - 1.5 * (q3 - q1), what="lower fence")

    # ------------------------------------------------------------------ box plots
    @staticmethod
    def _data_sets(b):
        """Two seven-value data sets with this five-number summary: the free
        values pushed as low, and as high, as the summary allows."""
        lo, q1, med, q3, hi = b["min"], b["q1"], b["median"], b["q3"], b["max"]
        return [[lo, q1, q1, med, med, q3, hi], [lo, q1, med, med, q3, q3, hi]]

    def _must(self, text, boxes):
        """Whether a statement about two box plots holds for every pair of the data sets above."""
        names = sorted(boxes, key=len, reverse=True)
        found = sorted((text.index(nm), nm) for nm in names if nm in text)
        if len(found) != 2:
            raise P.Mismatch(f"a statement must name both groups: {text}")
        p, q = boxes[found[0][1]], boxes[found[1][1]]
        outcomes = []
        for dp in self._data_sets(p):
            for dq in self._data_sets(q):
                share = lambda cond: sum(1 for v in dp if cond(v)) / len(dp)
                if text.startswith("At least 75%"):
                    outcomes.append(share(lambda v: v > statistics.median(dq)) >= 0.75)
                elif text.startswith("At least half"):
                    outcomes.append(share(lambda v: v > statistics.median(_halves(dq)[1])) >= 0.5)
                elif text.startswith("Every"):
                    outcomes.append(all(v > statistics.median(dq) for v in dp))
                elif text.startswith("The range"):
                    outcomes.append(max(dp) - min(dp) > max(dq) - min(dq))
                elif text.startswith("The interquartile range"):
                    iqr = lambda d: statistics.median(_halves(d)[1]) - statistics.median(_halves(d)[0])
                    outcomes.append(iqr(dp) > iqr(dq))
                elif text.startswith("At least 25%"):
                    outcomes.append(share(lambda v: v < min(dq)) >= 0.25)
                else:
                    raise P.Mismatch(f"unknown statement: {text}")
        return all(outcomes)

    def sf_boxplot(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        boxes = {b.get("label", ""): b for b in fig["boxes"]}
        if "must be true" in prompt:
            only(body, lambda t: self._must(t, boxes), "statement that must be true")
            return
        if len(boxes) == 2:
            m = re.search(r"How much greater is the (median|interquartile range) for (.+?) than (?:the median )?for (.+?)\?", prompt)
            p, q = boxes[m.group(2)], boxes[m.group(3)]
            f = (lambda b: b["median"]) if m.group(1) == "median" else (lambda b: b["q3"] - b["q1"])
            expect(f(p) > f(q), body, "the first group is not the greater")
            same(body, f(p) - f(q), what=m.group(1) + " difference")
            return
        b = boxes[""]
        five = [b["min"], b["q1"], b["median"], b["q3"], b["max"]]
        if "What is the median" in prompt:
            same(body, b["median"], what="median")
        elif "interquartile range" in prompt:
            same(body, b["q3"] - b["q1"], what="IQR")
        elif "What is the range" in prompt:
            same(body, b["max"] - b["min"], what="range")
        else:
            m = re.search(rf"are (greater than|less than|between) ({NUM})(?: and ({NUM}))?", prompt)
            a = five.index(float(m.group(2)))
            lo, hi = {"greater than": (a, 4), "less than": (0, a)}.get(m.group(1)) or (a, five.index(float(m.group(3))))
            same(body, 25 * (hi - lo), what="percent between quartiles")

    # ------------------------------------------------------------------ normal curves
    def sf_normal(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        pts = fig["lines"][0]["points"]
        mu = max(pts, key=lambda p: p[1])[0]
        ticks = [t["value"] if isinstance(t, dict) else t for t in fig["x_ticks"]]
        sd = ticks[1] - ticks[0]
        expect(len(ticks) == 7 and abs(ticks[3] - mu) < 1e-6, body, "the middle tick is not under the peak")
        stated = re.search(rf"mean ({NUM}) \S+ and standard deviation ({NUM})", prompt)
        if stated:
            expect(P._f(stated.group(1)) == mu and P._f(stated.group(2)) == sd, body, "the prompt's mean or SD is not the graph's")
        pc = re.search(rf"({NUM})(?:st|nd|rd|th) percentile", prompt)
        if pc:
            target = float(pc.group(1))
            only(body, lambda t: abs(_phi((P.lead(t) - mu) / sd) - target) < 0.6, f"value at the {target}th percentile")
            return
        m = re.search(rf"(less than|greater than|between) ({NUM})(?: and ({NUM}))? ", prompt)
        a = P._f(m.group(2))
        lo, hi = {"less than": (-math.inf, a), "greater than": (a, math.inf)}.get(m.group(1)) or (a, P._f(m.group(3) or "0"))
        area = (100 if hi == math.inf else _phi((hi - mu) / sd)) - (0 if lo == -math.inf else _phi((lo - mu) / sd))
        if fig.get("regions"):
            r = fig["regions"][0]
            expect(abs(r["from"] - max(lo, fig["x_min"])) < 1e-6 and abs(r["to"] - min(hi, fig["x_max"])) < 1e-6, body,
                   "the shaded part is not the part asked about")
        else:
            expect("shaded" not in prompt, body, "the prompt speaks of shading that is not drawn")
        many = re.search(rf"how many of ({NUM}) randomly chosen", prompt)
        scale = P._f(many.group(1)) / 100 if many else 1
        only(body, lambda t: abs(P.lead(t) - area * scale) < 0.6 * scale, f"area {area:.2f}%")

    # ------------------------------------------------------------------ probability distributions
    def sf_probdist(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        xs = np.array([float(c) for c in fig["bars"]["categories"]])
        ps = np.array(fig["bars"]["series"][0]["values"], dtype=float)
        gone = re.search(rf"bar for X = ({NUM}) has been left off", prompt)
        if gone:
            i = list(xs).index(float(gone.group(1)))
            expect(ps[i] == 0, body, "the bar said to be missing is drawn")
            ps[i] = 1 - ps.sum()
        expect(abs(ps.sum() - 1) < 1e-9 and (ps > 0).all(), body, "the probabilities do not add to 1")
        ev = re.search(rf"X is (at least|at most|more than|fewer than) ({NUM})\?", prompt)
        if ev:
            k = float(ev.group(2))
            keep = {"at least": xs >= k, "at most": xs <= k, "more than": xs > k, "fewer than": xs < k}[ev.group(1)]
            same(body, float(ps[keep].sum()), tol=1e-6, what="probability")
        else:
            same(body, float(xs @ ps), tol=1e-6, what="expected value")

    # ------------------------------------------------------------------ simulated results
    def sf_simulation(self, body, tier):
        sims, prompt = self._dots(body), body["prompt"]
        runs = len(sims)
        expect(f"simulated {runs} times" in prompt, body, "the prompt gives another number of simulated sets")
        cut = re.search(r"What is the (smallest|largest) number of .+ that would be convincing", prompt)
        if cut:
            top = int(grab(rf"({NUM}) (?:tosses|free throws|cards|rolls|orders|seeds)", prompt))
            if cut.group(1) == "smallest":
                ok = [c for c in range(top + 2) if sum(v >= c for v in sims) / runs <= 0.05]
                same(body, min(ok), what="cutoff")
            else:
                ok = [c for c in range(-1, top + 1) if sum(v <= c for v in sims) / runs <= 0.05]
                same(body, max(ok), what="cutoff")
            return
        two = re.search(rf"at least as far from ({NUM}), in either direction, as the observed ({NUM})", prompt)
        if two:
            center, x = float(two.group(1)), float(two.group(2))
            same(body, sum(abs(v - center) >= abs(x - center) for v in sims) / runs, what="two-sided share")
            return
        m = re.search(rf"({NUM}) or (more|fewer)", prompt.split("The dot plot shows")[1])
        x = float(m.group(1))
        k = sum(v >= x for v in sims) if m.group(2) == "more" else sum(v <= x for v in sims)
        expect(f"{x:g}" in nums_text(prompt.split("To see what chance")[0]), body, "the observed result is not the one asked about")
        same(body, k / runs if "estimated probability" in prompt else k, what="tail of the dot plot")

    # ------------------------------------------------------------------ scatterplots
    def sf_scatter(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        pts = np.array([[p["x"], p["y"]] for p in fig["points"]], dtype=float)
        x, y = pts[:, 0], pts[:, 1]
        r = float(np.corrcoef(x, y)[0, 1])
        if "closest to the correlation" in prompt:
            only(body, lambda t: abs(P._f(t.split("=")[1]) - r) < 0.05, f"r = {r:.3f}")
            near = sorted(abs(P._f(c["text"].split("=")[1]) - r) for c in body["choices"])
            expect(near[1] > 0.3, body, f"a second option is close to r = {r:.3f}")
            return
        if "departs most" in prompt:
            slopes = [(y[j] - y[i]) / (x[j] - x[i]) for i in range(len(x)) for j in range(i + 1, len(x)) if x[i] != x[j]]
            b = statistics.median(slopes)
            a = statistics.median(list(y - b * x))
            labeled = {p["label"]: abs(p["y"] - (a + b * p["x"])) for p in fig["points"] if p.get("label")}
            expect(sorted(labeled) == list("ABCD"), body, "four points should be labeled A to D")
            worst = max(labeled, key=labeled.get)
            ranked = sorted(labeled.values())
            expect(ranked[-1] >= 2.5 and ranked[-1] >= 2.2 * ranked[-2], body, f"the stray point is not clear: {labeled}")
            only(body, lambda t: t == f"Point {worst}", f"stray point {worst}")
            return
        lin = np.polyfit(x, y, 1)
        quad = np.polyfit(x, y, 2)
        ss = float(((y - y.mean()) ** 2).sum())
        gain = float(((y - np.polyval(lin, x)) ** 2).sum() - ((y - np.polyval(quad, x)) ** 2).sum()) / ss
        if abs(r) < 0.15 and gain < 0.3:
            form = "No clear association"
        else:
            form = ("Positive" if r > 0 else "Negative") + (" and curved" if gain > 0.06 else " and linear")
        expect(right_of(body).startswith(form), body, f"form: recomputed {form} (r = {r:.2f}, gain from a curve {gain:.3f})")
        if "linear" in form:
            expect(abs(r) > 0.9 and gain < 0.03, body, f"not clearly linear: r = {r:.2f}, gain {gain:.3f}")
        if "curved" in form:
            expect(gain > 0.1, body, f"not clearly curved: gain {gain:.3f}")

    # ------------------------------------------------------------------ lines of best fit, residual plots
    def sf_regression(self, body, tier):
        fig, prompt = fig_of(body), body["prompt"]
        pts = np.array([[p["x"], p["y"]] for p in fig["points"]], dtype=float)
        x, y = pts[:, 0], pts[:, 1]
        if "Which conclusion does the residual plot support" in prompt:
            n_pos, n_neg = int((y > 0).sum()), int((y < 0).sum())
            trend = float(np.corrcoef(x, y)[0, 1])
            bend = float(np.corrcoef((x - x.mean()) ** 2, y)[0, 1])
            if n_neg == 0:
                want = "The line is too low"
            elif n_pos == 0:
                want = "The line is too high"
            elif trend > 0.9:
                want = "The slope of the line is too small"
            elif trend < -0.9:
                want = "The slope of the line is too large"
            elif abs(bend) > 0.85:
                want = "A straight line is the wrong model"
            else:
                want = "The line fits well"
                expect(abs(trend) < 0.2 and abs(bend) < 0.4 and min(n_pos, n_neg) >= 3, body, f"not clearly patternless: trend {trend:.2f}, bend {bend:.2f}")
            expect(right_of(body).startswith(want), body, f"residual plot: recomputed {want!r}")
            return
        eq = re.search(rf"= ({NUM}) ([+−]) ({NUM})?\(", prompt)
        if eq:
            b0, b1 = P._f(eq.group(1)), P._f(eq.group(3) or "1") * (1 if eq.group(2) == "+" else -1)
            at = grab(rf"equal to ({NUM})\?", prompt)
            e = float(y[list(x).index(at)])
            expect(abs(np.polyfit(x, y, 1)[0]) < 1e-9 and abs(y.mean()) < 1e-9, body, "these are not the residuals of a least-squares line")
            same(body, b0 + b1 * at + e, what="observed value")
            return
        b1, b0 = (float(v) for v in np.polyfit(x, y, 1))
        (x0, y0), (x1, y1) = fig["lines"][0]["points"]
        expect(abs((y1 - y0) / (x1 - x0) - b1) < 1e-6 and abs(y0 - (b0 + b1 * x0)) < 1e-6, body, "the line drawn is not the least-squares line of the points")
        if "slope of the line" in prompt:
            same(body, b1, what="slope")
        elif "residual for this point" in prompt:
            m = re.search(rf"data points is \(({NUM}), ({NUM})\)", prompt)
            px, py = P._f(m.group(1)), P._f(m.group(2))
            expect(any(abs(px - a) < 1e-9 and abs(py - b) < 1e-9 for a, b in pts), body, "the point in the prompt is not plotted")
            same(body, py - (b0 + b1 * px), what="residual")
        else:
            at = grab(rf"is ({NUM})\?", prompt)
            same(body, b0 + b1 * at, what="prediction")


def nums_text(text):
    """The whole numbers in a text, as strings."""
    return re.findall(r"\d+", text)


def recompute(name, body, tier):
    getattr(Check(), name)(body, tier)


# The tier whose figure shows most of what a family can draw, for the preview pictures.
PREVIEW_TIER = {"sf_boxplot": "hard", "sf_regression": "hard", "sf_scatter": "hard", "sf_probdist": "hard", "sf_normal": "easy"}
PREVIEW_SEED = {}


# A second picture where one family draws two kinds of graph: (family, tier, seed, name of the picture).
PREVIEW_MORE = [("sf_regression", "medium", 7, "sf_regression_fit")]


def fixture():
    out = P.fixture(families(), PREVIEW_TIER, PREVIEW_SEED)
    for name, tier, seed, shown_as in PREVIEW_MORE:
        body = P.typical(families()[name], tier, seed)
        out.append({"name": shown_as, "tier": tier, "prompt": body["prompt"], "answer": right_of(body), "figure": fig_of(body)})
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["fixture"]:
        import json
        made = fixture()
        FIXTURE.write_text(json.dumps(made, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {FIXTURE.relative_to(ROOT)}: {len(made)} figures")
        return 0
    return P.main(argv, fams=families(), check=recompute, path=FIXTURE, tiers=PREVIEW_TIER, seeds=PREVIEW_SEED)


if __name__ == "__main__":
    sys.exit(main())
