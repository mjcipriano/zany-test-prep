"""The figure builders (tools/content_gen/figures.py) and the figure checks in
the content validator. See the "Figures" section of docs/question-rules.md."""
import copy
import importlib.util
import json
import math
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from content_gen import figures as F  # noqa: E402
from tests.test_validator import ToyExam  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def _demo_module():
    spec = importlib.util.spec_from_file_location("make_figures_demo", ROOT / "tools" / "make_figures_demo.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


DEMO = _demo_module()
FIGS = DEMO.demo()


def _graph(**more):
    fig = {"kind": "graph", "alt": "A graph used in a test of the validator.", "x_label": "x", "y_label": "y",
           "x_min": 0, "x_max": 10, "y_min": 0, "y_max": 10, "x_ticks": [0, 5, 10], "y_ticks": [0, 5, 10]}
    fig.update(more)
    return fig


def _diagram(*elements, **more):
    fig = {"kind": "diagram", "alt": "A diagram used in a test of the validator.", "width": 300, "height": 200,
           "elements": list(elements)}
    fig.update(more)
    return fig


class DemoTests(unittest.TestCase):
    def test_every_demo_figure_is_valid_and_described(self):
        self.assertGreaterEqual(len(FIGS), 30)
        for name, fig in FIGS.items():
            with self.subTest(figure=name):
                self.assertEqual(F.validate(fig), [])
                self.assertIn(fig["kind"], ("graph", "diagram"))
                self.assertGreaterEqual(len(fig["alt"]), 40)
                # nothing in the description is left over from a format string
                self.assertNotIn("None", fig["alt"])
                self.assertNotIn("  ", fig["alt"])
                self.assertNotRegex(fig["alt"], r"\d\.\d{5,}")
                json.dumps(fig)                       # plain data only: no functions, no tuples that matter

    def test_fixture_files_match_the_builders(self):
        """Run tools/make_figures_demo.py after changing a builder."""
        on_disk = json.loads((ROOT / "test" / "fixtures" / "figures_demo.json").read_text(encoding="utf-8"))
        self.assertEqual(on_disk, json.loads(json.dumps(FIGS)))
        dart = (ROOT / "test" / "fixtures" / "figures_demo.dart").read_text(encoding="utf-8")
        compact = json.dumps(FIGS, ensure_ascii=False, separators=(",", ":"))
        self.assertIn(f"r'''{compact}'''", dart)

    def test_descriptions_differ_from_the_first_words(self):
        """The duplicate check in validate_content.py reads the start of a
        figure's data, where the description sits, so two figures of one type
        must not open with the same stock phrase."""
        starts = [fig["alt"][:40] for fig in FIGS.values()]
        self.assertEqual(len(set(starts)), len(starts))

    def test_builders_do_not_depend_on_the_hash_seed(self):
        outs = set()
        for seed in ("1", "77"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            code = ("import json, sys; sys.path.insert(0, 'tools'); import make_figures_demo as m; "
                    "print(json.dumps(m.demo(), sort_keys=True))")
            outs.add(subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True,
                                    check=True).stdout)
        self.assertEqual(len(outs), 1)

    def test_every_element_type_and_graph_form_is_in_the_demo(self):
        types = {e["type"] for fig in FIGS.values() if fig["kind"] == "diagram" for e in fig["elements"]}
        self.assertEqual(types, set(F.ELEMENT_TYPES))
        graphs = [fig for fig in FIGS.values() if fig["kind"] == "graph"]
        for key in ("lines", "points", "regions", "histogram", "bars", "dots", "boxes", "legend", "guides", "hlines",
                    "vlines"):
            self.assertTrue(any(key in g for g in graphs), key)
        lines = [ln for g in graphs for ln in g.get("lines", ())]
        for key in ("curve", "segments", "arrows", "markers", "dashed"):
            self.assertTrue(any(key in ln for ln in lines), key)
        self.assertTrue(any(isinstance(t, dict) for g in graphs for t in g.get("x_ticks", ())))
        self.assertTrue(any(p.get("open") for g in graphs for p in g.get("points", ())))


class GraphBuilderTests(unittest.TestCase):
    def test_axis_ticks(self):
        self.assertEqual(F.axis(0, 10, 2)["ticks"], [0, 2, 4, 6, 8, 10])
        self.assertEqual(F.axis(-1, 1, 0.5)["ticks"], [-1, -0.5, 0, 0.5, 1])
        ax = F.axis(0, math.pi, ticks=[0, (math.pi, "π")])
        self.assertEqual(ax["ticks"], [0, {"value": math.pi, "label": "π"}])
        with self.assertRaises(ValueError):
            F.axis(0, 10)

    def test_a_function_is_cut_where_it_leaves_the_axes(self):
        fig = F.curve("", "x", "y", (-4, 4, 1), (-4, 4, 1), [("h", lambda x: 1 / x)])
        segs = fig["lines"][0]["segments"]
        self.assertEqual(len(segs), 2)
        for seg in segs:
            for x, y in seg:
                self.assertTrue(-4 <= x <= 4 and -4 <= y <= 4, (x, y))
        # each branch runs right up to the edge of the plot
        self.assertAlmostEqual(segs[0][-1][1], -4, places=1)
        self.assertAlmostEqual(segs[1][0][1], 4, places=1)
        self.assertIn("2 pieces", fig["alt"])

    def test_a_function_outside_its_domain_is_skipped(self):
        fig = F.curve("", "x", "y", (-2, 4, 1), (0, 2, 1), [("r", lambda x: math.sqrt(x))])
        pts = fig["lines"][0]["points"]
        self.assertGreaterEqual(pts[0][0], 0)
        self.assertEqual(pts[-1], [4, 2])
        with self.assertRaises(ValueError):
            F.curve("", "x", "y", (0, 1, 1), (0, 1, 1), [("off", lambda x: 5)])

    def test_curve_through_points_is_marked_for_smoothing(self):
        fig = F.curve("", "x", "y", (0, 4, 1), (0, 4, 1), [("c", [(0, 4), (2, 1), (4, 3)])])
        self.assertTrue(fig["lines"][0]["curve"])
        self.assertIn("c curves from (0, 4), down to a low point at (2, 1), then up to (4, 3).", fig["alt"])

    def test_graph_description_says_what_is_drawn(self):
        fig = FIGS["surplus"]
        for words in ("D runs from (0, 18) to (90, 0)", "Point E is at (40, 10)", "labelled CS",
                      "Horizontal axis: Quantity (units), 0 to 100", "Vertical axis: Price ($), 0 to 20"):
            self.assertIn(words, fig["alt"])
        self.assertIn("The area under v from 2 to 6", FIGS["curve_area"]["alt"])
        self.assertIn("marked at 0, π/2, π, 3π/2 and 2π", FIGS["sine"]["alt"])
        # a true minus sign, which a screen reader says as "minus"
        self.assertIn("(−4, −1)", FIGS["piecewise"]["alt"])

    def test_piecewise_marks_open_and_closed_ends(self):
        fig = FIGS["piecewise"]
        marks = {(p["x"], p["y"]): bool(p.get("open")) for p in fig["points"]}
        self.assertEqual(marks, {(-4, -1): False, (-1, 2): True, (-1, 0): False, (2, 3): True, (2, -2): False})
        self.assertEqual(fig["lines"][2]["arrows"], "end")
        self.assertIn("open circle, not included", fig["alt"])
        self.assertIn("filled dot, included", fig["alt"])
        self.assertIn("3 parts", fig["alt"])
        self.assertIn("(a curve going down to a low point at (0, \u22121), then up to (2, 3))", fig["alt"])

    def test_turning_points_are_exact_and_named_the_right_way_up(self):
        alt = FIGS["cost_curves"]["alt"]
        self.assertIn("MC curves from (0, 7.6), down to a low point at (30, 4)", alt)
        self.assertIn("AVC curves from (0, 7.6), down to a low point at (45, 4.9), then up to (100, 8.93)", alt)
        self.assertIn("up to a high point at (4, 8), then down to (8, 0)", FIGS["curve_area"]["alt"])
        self.assertIn([4, 8], FIGS["curve_area"]["lines"][0]["points"])

    def test_histogram_bars_dots_and_boxes(self):
        h = FIGS["histogram"]
        self.assertEqual(h["histogram"], {"edges": [4, 6, 8, 10, 12, 14, 16], "counts": [2, 5, 11, 13, 6, 3]})
        self.assertGreaterEqual(h["y_max"], 13)
        self.assertIn("8 to 10: 11", h["alt"])
        with self.assertRaises(ValueError):
            F.histogram("", "x", "n", [0, 1, 2], [3])
        b = FIGS["grouped_bars"]
        self.assertEqual([s["label"] for s in b["bars"]["series"]], ["2022", "2023", "2024"])
        self.assertIn("Low Meadow: 2022 45, 2023 41, 2024 50", b["alt"])
        self.assertTrue(FIGS["bars"]["alt"].startswith("Mon: 14; Tue: 9;"))
        with self.assertRaises(ValueError):
            F.bar_chart("", "", "y", ["a", "b"], [1])
        with self.assertRaises(ValueError):
            F.bar_chart("", "", "y", ["a", "b"], [1, -2])
        d = FIGS["dot_plot"]
        self.assertEqual(d["dots"]["values"], [[0, 2], [1, 4], [2, 6], [3, 3], [4, 2], [5, 2], [7, 1]])
        self.assertIn("6 dots at 2", d["alt"])
        self.assertIn("1 dot at 7", d["alt"])
        self.assertEqual(F.dot_plot("", "x", {3: 2, 1: 1}, (0, 4, 1))["dots"]["values"], [[1, 1], [3, 2]])
        box = FIGS["boxplots"]
        self.assertEqual(box["boxes"][1]["outliers"], [30])
        self.assertIn("Class B: minimum 48, first quartile 66, median 72, third quartile 75, maximum 84, an outlier at 30",
                      box["alt"])

    def test_five_number_summary(self):
        self.assertEqual(F.five_number([1, 2, 3, 4, 5, 6, 7, 8]), (1, 2.5, 4.5, 6.5, 8))
        self.assertEqual(F.five_number([7, 1, 3, 5, 9]), (1, 2, 5, 8, 9))

    def test_line_graph_and_scatter(self):
        lg = FIGS["line_graph"]
        self.assertTrue(lg["legend"])
        self.assertTrue(all(ln["markers"] for ln in lg["lines"]))
        self.assertIn("South pond: (2019, 44)", lg["alt"])
        sc = FIGS["scatter"]
        self.assertEqual(len(sc["points"]), 9)
        self.assertIn("Scatterplot of 9 points", sc["alt"])
        self.assertIn("Fit runs from (0, 46) to (10, 92)", sc["alt"])

    def test_a_builder_refuses_to_return_a_bad_figure(self):
        with self.assertRaises(ValueError):
            F.graph("", "x", "y", (0, 10, 5), (0, 10, 5), lines=[F.line("L", [(0, 0), (12, 3)])])
        with self.assertRaises(ValueError):
            F.diagram([F.rect(0, 0, 400, 20)], alt="A rectangle that is wider than the canvas.", height=100)
        with self.assertRaises(ValueError):
            F.diagram([F.text(10, 10, "x")], alt="short", height=100)


class DiagramBuilderTests(unittest.TestCase):
    def test_free_body(self):
        fig = FIGS["free_body"]
        forces = [e for e in fig["elements"] if e["type"] == "force"]
        self.assertEqual([f["label"] for f in forces], ["N", "mg", "F", "f"])
        length = {f["label"]: f["length"] for f in forces}
        self.assertEqual(length["N"], length["mg"])
        self.assertAlmostEqual(length["F"] / length["f"], 3, places=1)
        self.assertIn("N points straight up", fig["alt"])
        self.assertIn("f points to the left", fig["alt"])
        self.assertIn("longest first: F; then N and mg (equal); then f", fig["alt"])
        slope = FIGS["free_body_incline"]
        self.assertIn("30°", slope["alt"])
        self.assertIn("up and to the left, 60° above the horizontal", slope["alt"])

    def test_force_names_stay_on_the_canvas(self):
        fig = F.free_body([("Tension", 0, 5), ("Friction", 180, 5), ("Normal force", 90, 1), ("Weight", 270, 1),
                           ("Push", 40, 3), ("Drag", 215, 4)])
        self.assertEqual(F.validate(fig), [])
        for f in (e for e in fig["elements"] if e["type"] == "force"):
            a = math.radians(f["angle"])
            ux, uy = math.cos(a), -math.sin(a)
            w, h = F.text_width(f["label"]), 14
            # the app centres the name this far past the arrowhead
            reach = f["length"] + 5 + (abs(ux) * w + abs(uy) * h) / 2
            cx, cy = f["from"][0] + ux * reach, f["from"][1] + uy * reach
            self.assertTrue(0 <= cx - w / 2 and cx + w / 2 <= F.W, f)
            self.assertTrue(0 <= cy - h / 2 and cy + h / 2 <= fig["height"], f)
            self.assertGreaterEqual(f["length"], 14)
        with self.assertRaises(ValueError):
            F.free_body([("The tension in the long rope", 0), ("W", 270)])

    def test_circuit(self):
        fig = FIGS["circuit"]
        kinds = [e["type"] for e in fig["elements"]]
        self.assertEqual(kinds.count("resistor"), 3)
        self.assertEqual(kinds.count("battery"), 1)
        self.assertEqual(kinds.count("ammeter"), 1)
        self.assertEqual(kinds.count("switch"), 1)
        for e in fig["elements"]:
            if e["type"] in ("resistor", "battery", "ammeter", "switch"):
                self.assertGreaterEqual(math.dist(e["from"], e["to"]), 40)
        self.assertIn("a parallel section with 2 branches (branch 1: a resistor (R₂ = 6 Ω); branch 2: a resistor (R₃ = 3 Ω))",
                      fig["alt"])
        self.assertIn("a closed switch (S)", fig["alt"])
        self.assertTrue(fig["alt"].startswith("A battery (12 V)"))
        with self.assertRaises(ValueError):
            F.circuit([("resistor", f"R{i}") for i in range(6)])
        with self.assertRaises(ValueError):
            F.circuit([("teapot", "T")])

    def test_food_web(self):
        fig = FIGS["food_web"]
        self.assertEqual(sum(e["type"] == "arrow" for e in fig["elements"]), 9)
        self.assertIn("Rabbit is eaten by Fox and Hawk", fig["alt"])
        boxes = {e["label"]: e for e in fig["elements"] if e["type"] == "rect"}
        self.assertLess(boxes["Hawk"]["y"], boxes["Fox"]["y"])            # the top predator is at the top
        self.assertLess(boxes["Fox"]["y"], boxes["Grass"]["y"])
        # an arrow that would cross a third organism's box is bent round it
        self.assertTrue(any(e.get("bend") for e in fig["elements"] if e["type"] == "arrow"))
        with self.assertRaises(ValueError):
            F.food_web([["Grass"], ["Rabbit"]], [("Grass", "Wolf")])

    def test_cycle(self):
        fig = FIGS["cycle"]
        arrows = [e for e in fig["elements"] if e["type"] == "arrow"]
        self.assertEqual(len(arrows), 7)
        self.assertEqual(sum(1 for a in arrows if a.get("bend")), 2)   # the two between air and plants bow apart
        self.assertIn("Plants to Animals (feeding)", fig["alt"])
        grid = F.cycle(["A", "B", "C"], [("A", "B", "x"), ("B", "C", "y")], positions={"A": (0, 0), "B": (1, 0), "C": (1, 1)})
        self.assertEqual(F.validate(grid), [])
        with self.assertRaises(ValueError):
            F.cycle(["A", "B"], [("A", "Z", "x")])

    def test_layers(self):
        soil = FIGS["soil"]
        bands = [e for e in soil["elements"] if e["type"] == "band"]
        self.assertEqual([b["label"] for b in bands], ["O horizon", "A horizon", "E horizon", "B horizon", "C horizon",
                                                       "R horizon"])
        self.assertEqual(sorted(b["y"] for b in bands), [b["y"] for b in bands])
        self.assertIn("From top to bottom: O horizon (leaf litter, humus); A horizon (topsoil)", soil["alt"])
        pyramid = FIGS["pyramid"]
        tiers = [e for e in pyramid["elements"] if e["type"] == "polygon"]
        widths = [max(p[0] for p in t["points"]) - min(p[0] for p in t["points"]) for t in tiers]
        self.assertEqual(widths, sorted(widths))
        self.assertIn("Producers (10,000 kJ)", pyramid["alt"])
        self.assertIn("narrowest at the top", pyramid["alt"])

    def test_trees(self):
        clade = FIGS["cladogram"]
        self.assertIn("[Lamprey, [Shark, [Frog, [Lizard, Mouse]]]]", clade["alt"])
        self.assertIn("jaws on the branch leading to Shark, Frog, Lizard and Mouse", clade["alt"])
        self.assertIn("hair on the branch leading to Mouse", clade["alt"])
        leaves = [e for e in clade["elements"] if e["type"] == "text" and e.get("anchor") == "start" and e.get("size") is None]
        self.assertEqual(len({e["x"] for e in leaves}), 1)              # the named groups line up
        prob = FIGS["probability_tree"]
        self.assertIn("Rain [0.3], then Late [0.4]", prob["alt"])
        self.assertIn("No rain [0.7], then On time [0.9]", prob["alt"])
        self.assertEqual(sorted(e["label"] for e in prob["elements"] if e["type"] == "arrow"),
                         ["0.1", "0.3", "0.4", "0.6", "0.7", "0.9"])
        short = F.tree(F.node("", F.node("A", edge="x"), F.node("B")), style="cladogram")
        self.assertTrue(any(e.get("text") == "x" for e in short["elements"]))   # a short trait is written on its branch

    def test_pedigree(self):
        fig = FIGS["pedigree"]
        people = [e for e in fig["elements"] if e["type"] in ("male", "female")]
        self.assertEqual(len(people), 9)
        self.assertEqual(sum(1 for p in people if p.get("filled")), 3)
        self.assertEqual(sum(1 for p in people if p.get("half")), 1)
        self.assertIn("I-1 unaffected male, I-2 affected female", fig["alt"])
        self.assertIn("II-3 and II-4 are a couple with children III-1, III-2 and III-3", fig["alt"])
        self.assertIn("half-filled symbol is a carrier", fig["alt"])
        with self.assertRaises(ValueError):
            F.pedigree([[("a", "M"), ("b", "F"), ("c", "F")]], [("a", "c", [])])
        with self.assertRaises(ValueError):
            F.pedigree([[("a", "X")]], [])

    def test_venn(self):
        two = FIGS["venn"]
        self.assertIn("In Plays a sport only: 14", two["alt"])
        self.assertIn("In both: 6", two["alt"])
        self.assertIn("Outside both circles: 3", two["alt"])
        three = FIGS["venn3"]
        self.assertIn("In Art and Band but not Chess: 4", three["alt"])
        self.assertIn("In all three: 1", three["alt"])
        self.assertEqual(sum(e["type"] == "circle" for e in three["elements"]), 6)
        with self.assertRaises(ValueError):                              # a phrase that cannot fit its region
            F.venn(("A", "B", "C"), {"ABC": "ribosomes and DNA"})
        with self.assertRaises(ValueError):
            F.venn(("A",), {})

    def test_network_flowchart_rings_sectors_particles(self):
        net = FIGS["network"]
        self.assertIn("Lines join A and B (4)", net["alt"])
        self.assertEqual(sum(e["type"] == "circle" for e in net["elements"]), 5)
        flow = FIGS["flowchart"]
        self.assertIn("Step 3. Decision: n > 0? (if yes, go to step 4; if no, go to step 6).", flow["alt"])
        self.assertIn("Step 6. End: Stop (the chart ends here).", flow["alt"])
        self.assertTrue(any(e.get("via") for e in flow["elements"]))     # the loop back goes round the side
        with self.assertRaises(ValueError):
            F.flowchart([("a", "process", "A")], [("a", "b")])
        rings = FIGS["rings"]
        radii = [e["r"] for e in rings["elements"] if e["type"] == "circle" and e.get("fill") != "surface"]
        self.assertEqual(sorted(radii, reverse=True), radii)
        self.assertIn("From the centre outward: 1 Central business district; 2 Zone of transition", rings["alt"])
        with self.assertRaises(ValueError):
            F.rings(list("abcdefg"))
        pie = FIGS["sectors"]
        wedges = [e for e in pie["elements"] if e["type"] == "wedge"]
        self.assertAlmostEqual(sum(abs(w["sweep"]) for w in wedges), 360, places=1)
        self.assertEqual(abs(wedges[0]["sweep"]), 108)
        self.assertIn("1 Coal 30%", pie["alt"])
        self.assertIn("marked CBD", FIGS["sector_model"]["alt"])
        parts = FIGS["particles"]
        self.assertEqual([len(e["points"]) for e in parts["elements"] if e["type"] == "dots"], [20, 20, 20, 1])
        self.assertIn("Gas: 20 water, spread through the box", parts["alt"])
        mix = FIGS["particles_mix"]
        self.assertIn("Before: 8 hydrogen and 4 oxygen", mix["alt"])
        self.assertIn("oxygen is an open circle; water is a filled square", mix["alt"])
        self.assertEqual(F.particles([("One", {"a": 9})], seed=3), F.particles([("One", {"a": 9})], seed=3))
        self.assertNotEqual(F.particles([("One", {"a": 9})], seed=3), F.particles([("One", {"a": 9})], seed=4))
        with self.assertRaises(ValueError):
            F.particles([("Full", {"a": 500})])

    def test_particles_do_not_overlap(self):
        for name in ("particles", "particles_mix"):
            fig = FIGS[name]
            boxes = [e for e in fig["elements"] if e["type"] == "rect"]
            pts = [(p, e["r"]) for e in fig["elements"] if e["type"] == "dots" for p in e["points"]
                   if p[1] < boxes[0]["y"] + boxes[0]["h"]]
            for i, (p, r) in enumerate(pts):
                self.assertTrue(any(b["x"] + r <= p[0] <= b["x"] + b["w"] - r for b in boxes), p)
                for q, _ in pts[:i]:
                    self.assertGreaterEqual(math.dist(p, q), 2 * r - 0.2, (name, p, q))

    def test_text_measure(self):
        self.assertGreater(F.text_width("mmmm"), F.text_width("iiii"))
        self.assertAlmostEqual(F.text_width("abc", 24), 2 * F.text_width("abc", 12))
        self.assertEqual(F.wrap("one two three", 1000), ["one two three"])
        self.assertEqual(F.wrap("Carbon dioxide in the air", 82), ["Carbon", "dioxide in the", "air"])
        self.assertEqual(F.stimulus({"kind": "rect"}), {"type": "figure", "figure": {"kind": "rect"}})


class ValidateTests(unittest.TestCase):
    def assertProblem(self, fig, words):
        errors = F.validate(fig)
        self.assertTrue(any(words in e for e in errors), f"expected {words!r} in {errors}")

    def test_sound_figures_have_no_problems(self):
        self.assertEqual(F.validate(_graph()), [])
        self.assertEqual(F.validate(_diagram(F.rect(10, 10, 50, 50))), [])
        # the geometry figures of the first exams carry no description
        for kind in F.LEGACY_KINDS:
            self.assertEqual(F.validate({"kind": kind, "labels": {"a": "3"}}), [])

    def test_kind_and_description(self):
        self.assertProblem({"kind": "hologram", "alt": "x" * 30}, "unknown figure kind 'hologram'")
        self.assertProblem({"alt": "x" * 30}, "unknown figure kind None")
        self.assertProblem("graph", "not an object")
        for make in (_graph, _diagram):
            fig = make()
            if make is _diagram:
                fig["elements"] = [F.rect(1, 1, 5, 5)]
            for alt in (None, "", "   ", "too short"):
                bad = dict(fig, alt=alt)
                if alt is None:
                    del bad["alt"]
                self.assertProblem(bad, "needs an alt description")
        self.assertProblem({"kind": "rect", "alt": " "}, "alt is empty")
        self.assertProblem(_graph(caption=""), "caption is empty")

    def test_points_outside_the_axes(self):
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[0, 0], [11, 5]]}]), "outside the axes: [11, 5]")
        self.assertProblem(_graph(lines=[{"label": "L", "segments": [[[0, 0], [1, 1]], [[2, 2], [3, -1]]]}]),
                           "outside the axes")
        self.assertProblem(_graph(points=[{"x": 4, "y": 12, "label": "P"}]), "point 'P' is outside the axes")
        self.assertProblem(_graph(hlines=[{"y": 40, "label": "cap"}]), "hlines entry")
        self.assertProblem(_graph(vlines=[{"x": -1}]), "vlines entry")
        self.assertProblem(_graph(guides=[{"x": 4, "y": 99}]), "guide")
        self.assertProblem(_graph(notes=[{"x": 4, "y": 99, "text": "n"}]), "note")
        self.assertProblem(_graph(x_ticks=[0, 5, 20]), "x tick 20 is outside the axis")
        self.assertProblem(_graph(regions=[{"kind": "polygon", "points": [[0, 0], [5, 5], [5, 50]]}]), "inside the axes")
        self.assertProblem(_graph(histogram={"edges": [0, 5, 12], "counts": [1, 2]}), "outside the horizontal axis")
        self.assertProblem(_graph(histogram={"edges": [0, 5, 10], "counts": [1, 20]}), "outside the vertical axis")
        self.assertEqual(F.validate(_graph(lines=[{"label": "edge", "points": [[0, 0], [10, 10]]}])), [])

    def test_malformed_graphs(self):
        self.assertProblem(_graph(x_max=0), "x axis range is not valid")
        self.assertProblem(_graph(y_ticks=[]), "needs y_ticks")
        self.assertProblem(_graph(x_ticks=[{"value": 5, "label": ""}]), "has no label")
        self.assertProblem(_graph(colour="red"), "unknown key 'colour'")
        self.assertProblem(_graph(lines=[{"label": "L"}]), "needs points or segments")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[1, 1]]}]), "at least two")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[1, 1], [2, "x"]]}]), "at least two [x, y] points")
        self.assertProblem(_graph(lines=["L"]), "is not an object")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[0, 0], [1, 1]], "style": "wavy"}]), "unknown style")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[0, 0], [1, 1]], "arrows": "all"}]), "unknown arrows")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[0, 0], [1, 1]], "markers": "star"}]), "unknown marker")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[0, 0], [1, 1]], "color": "#ff0000"}]), "not in the palette")
        self.assertProblem(_graph(lines=[{"label": "L", "points": [[0, 0], [1, 1]], "label_at": "middle"}]), "label_at")
        self.assertProblem(_graph(legend=True, lines=[{"label": "", "points": [[0, 0], [1, 1]]}]), "label on every line")
        self.assertProblem(_graph(points=[{"x": "4", "y": 1}]), "needs numeric x and y")
        self.assertProblem(_graph(points=[{"x": 4, "y": 1, "label_pos": "up"}]), "unknown label_pos")
        line = {"label": "L", "points": [[2, 2], [8, 8]]}
        self.assertProblem(_graph(lines=[line], regions=[{"kind": "under", "line": "M", "from": 3, "to": 5}]),
                           "refers to a line that is not in the graph")
        self.assertProblem(_graph(lines=[line], regions=[{"kind": "under", "line": "L", "from": 5, "to": 3}]),
                           "needs from < to")
        self.assertProblem(_graph(lines=[line], regions=[{"kind": "under", "line": "L", "from": 0, "to": 5}]),
                           "beyond line 'L'")
        self.assertProblem(_graph(lines=[line], regions=[{"kind": "between", "lines": ["L"], "from": 3, "to": 5}]),
                           "refers to a line")
        self.assertProblem(_graph(lines=[line], regions=[{"kind": "blob"}]), "kind under, between or polygon")
        back = {"label": "B", "points": [[2, 2], [8, 8], [5, 9]]}
        self.assertProblem(_graph(lines=[back], regions=[{"kind": "under", "line": "B", "from": 3, "to": 5}]),
                           "doubles back")
        self.assertEqual(F.validate(_graph(lines=[line], regions=[{"kind": "under", "line": 0, "from": 3, "to": 5}])), [])
        self.assertProblem(_graph(histogram={"edges": [0, 5], "counts": [1, 2]}), "one more edge than counts")
        self.assertProblem(_graph(histogram={"edges": [0, 5, 5], "counts": [1, 2]}), "edges must increase")

    def test_malformed_bars_dots_and_boxes(self):
        bars = {"kind": "graph", "alt": "A bar chart used in a test of the validator.", "y_max": 10, "y_ticks": [0, 5, 10]}
        ok = dict(bars, bars={"categories": ["a", "b"], "series": [{"label": "", "values": [1, 2]}]})
        self.assertEqual(F.validate(ok), [])
        self.assertProblem(dict(bars, bars={"categories": ["a", "b"], "series": [{"values": [1]}]}), "one number for each")
        self.assertProblem(dict(bars, bars={"categories": ["a"], "series": [{"values": [50]}]}), "outside the vertical axis")
        self.assertProblem(dict(bars, bars={"categories": [], "series": []}), "need categories and series")
        self.assertProblem(dict(bars, bars={"categories": ["a"], "series": [{"values": [1]}, {"label": "x", "values": [2]}]}),
                           "label on every series")
        self.assertProblem(dict(bars, bars={"categories": ["a"], "series": [{"label": str(i), "values": [1]} for i in range(5)]}),
                           "at most four series")
        self.assertProblem(dict(ok, lines=[{"label": "L", "points": [[0, 0], [1, 1]]}]), "cannot also carry lines")
        self.assertProblem(dict(ok, boxes=[]), "mixes bars and boxes")
        dots = {"kind": "graph", "alt": "A dot plot used in a test of the validator.", "x_min": 0, "x_max": 5,
                "x_ticks": [0, 5]}
        self.assertEqual(F.validate(dict(dots, dots={"values": [[1, 3]]})), [])
        self.assertProblem(dict(dots, dots={"values": [[9, 3]]}), "outside the axis")
        self.assertProblem(dict(dots, dots={"values": [[1, 30]]}), "whole number from 1 to 12")
        self.assertProblem(dict(dots, dots={"values": []}), "[value, count] pairs")
        box = {"label": "A", "min": 1, "q1": 2, "median": 3, "q3": 4, "max": 5}
        self.assertEqual(F.validate(dict(dots, boxes=[box])), [])
        self.assertProblem(dict(dots, boxes=[dict(box, q1=3.5)]), "must not decrease")
        self.assertProblem(dict(dots, boxes=[dict(box, max=9)]), "outside the axis")
        self.assertProblem(dict(dots, boxes=[dict(box, outliers=[-3])]), "outside the axis")
        self.assertProblem(dict(dots, boxes=[{"label": "A", "min": 1}]), "needs min, q1, median, q3 and max")
        self.assertProblem(dict(dots, boxes=[box, dict(box, label="")]), "need a label each")
        self.assertProblem(dict(dots, boxes=[box] * 5), "one to four box plots")

    def test_malformed_diagrams(self):
        self.assertProblem(_diagram(), "needs a list of elements")
        self.assertProblem(_diagram(F.rect(0, 0, 5, 5), width=0), "positive width and height")
        self.assertProblem(_diagram(F.rect(0, 0, 5, 5), height=600), "1.6 times as tall")
        self.assertProblem(_diagram({"type": "hologram"}), "unknown type 'hologram'")
        self.assertProblem(_diagram("rect"), "unknown type None")
        self.assertProblem(_diagram({"type": "rect", "x": 1, "y": 1, "w": 10}), "missing or has a malformed h")
        self.assertProblem(_diagram({"type": "arrow", "from": [1, 1], "to": [2]}), "malformed to")
        self.assertProblem(_diagram({"type": "polygon", "points": [[1, 1], "x"]}), "malformed points")
        self.assertProblem(_diagram({"type": "dots", "points": []}), "malformed points")
        self.assertProblem(_diagram(F.rect(10, 10, 0, 5)), "positive w and h")
        self.assertProblem(_diagram(F.circle(10, 10, 0)), "positive r")
        self.assertProblem(_diagram(F.rect(250, 10, 80, 20)), "outside the canvas at (330, 30)")
        self.assertProblem(_diagram(F.circle(10, 10, 30)), "outside the canvas")
        self.assertProblem(_diagram(F.text(150, 260, "low")), "outside the canvas")
        self.assertProblem(_diagram(F.arrow((10, 10), (20, 20), via=[(500, 5)])), "outside the canvas")
        self.assertProblem(_diagram(F.force((280, 100), 0, 60, "F")), "outside the canvas")
        self.assertProblem(_diagram({"type": "force", "from": [10, 10]}), "an angle and a positive length")
        self.assertProblem(_diagram(F.rect(1, 1, 9, 9, fill="#ff0000")), "is not a palette name")
        self.assertProblem(_diagram(F.rect(1, 1, 9, 9, stroke="red")), "is not a palette name")
        self.assertProblem(_diagram(F.text(10, 10, "t", size="huge")), "is not xs, s, m or l")
        self.assertProblem(_diagram(F.text(10, 10, "t", anchor="left")), "anchor")
        self.assertProblem(_diagram({"type": "text", "x": 5, "y": 5, "text": " "}), "has no text")
        self.assertProblem(_diagram(F.arrow((1, 1), (9, 9), heads="three")), "heads")
        self.assertProblem(_diagram(F.resistor((10, 10), (25, 10), "R")), "shorter than 30 units")
        self.assertEqual(F.validate(_diagram(F.rect(1, 1, 9, 9, fill="none", stroke="muted"))), [])

    def test_characters_the_font_lacks(self):
        self.assertProblem(_diagram(F.text(50, 50, "n ← n + 1")), "arrow character")
        self.assertProblem(_graph(x_label="time →"), "arrow character")
        # the description is read aloud, not drawn, so it may say anything
        self.assertEqual(F.validate(_graph(alt="The graph shows A → B over a period of time.")), [])

    def test_every_released_figure_is_valid(self):
        """Figures already in the bank must keep passing (graphs written
        before this module existed use the original keys only)."""
        checked = 0
        for path in sorted((ROOT / "assets" / "content").glob("*.bundle.json")):
            for q in json.loads(path.read_text(encoding="utf-8")).get("questions", []):
                fig = (q.get("stimulus") or {}).get("figure")
                if fig is not None:
                    checked += 1
                    self.assertEqual(F.validate(fig), [], q["question_id"])
        self.assertGreater(checked, 2000)


class ContentValidatorTests(unittest.TestCase):
    """validate_content.py reports a bad figure as an error on its question."""

    def _errors(self, figure):
        toy = ToyExam()
        first = toy.questions[toy.lessons[0]["lesson_id"]][0]
        first["stimulus"] = {"type": "figure", "figure": figure}
        rep = toy.write().validate()
        return [e for e in rep.errors if "figure" in e], rep

    def test_good_figures_pass(self):
        for name in ("cost_curves", "food_web", "boxplots"):
            errors, rep = self._errors(copy.deepcopy(FIGS[name]))
            self.assertEqual(errors, [])
            self.assertEqual(sum(rep.stats["figures"].values()), 1)
            self.assertEqual(rep.stats["figures_without_alt"], 0)

    def test_bad_figures_are_errors(self):
        cases = [({"kind": "hologram", "alt": "A figure of a kind the app cannot draw."}, "unknown figure kind"),
                 ({k: v for k, v in FIGS["histogram"].items() if k != "alt"}, "needs an alt description"),
                 (_graph(lines=[{"label": "L", "points": [[0, 0], [30, 5]]}]), "outside the axes"),
                 (_diagram({"type": "rect", "x": 1}), "malformed")]
        for figure, words in cases:
            errors, _ = self._errors(figure)
            self.assertTrue(any(words in e for e in errors), (words, errors))
            self.assertTrue(all(e.startswith("question toy-math-adding-0-q00: figure:") for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
