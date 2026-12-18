#!/usr/bin/env python3
"""One figure of every type, built with ``content_gen.figures``.

Writes ``test/fixtures/figures_demo.json`` (used by the Flutter widget tests
and by the screenshot previews in ``test/screenshots/figures_preview_test.dart``)
and the same data as a Dart string in ``test/fixtures/figures_demo.dart``
(a device test cannot read a file from the repository). Run it after changing
a builder:

    python3 tools/make_figures_demo.py

``tools/tests/test_figures.py`` fails when the committed files are out of date.
The figures double as examples of each builder; the numbers in them are made
up for the demonstration and are not course content.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_gen import figures as F  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
JSON_OUT = ROOT / "test" / "fixtures" / "figures_demo.json"
DART_OUT = ROOT / "test" / "fixtures" / "figures_demo.dart"


def demo():
    """Every demonstration figure, by name."""
    figs = {}

    # ----------------------------------------------------------------------- graphs
    figs["curve_area"] = F.curve(
        "Speed of a cart", "Time (s)", "Speed (m/s)", (0, 8, 1), (0, 10, 2),
        [("v", lambda t: 8 - 0.5 * (t - 4) ** 2)],
        regions=[F.under("v", 2, 6, label="A")])

    figs["piecewise"] = F.piecewise(
        "The function f", "x", "y", (-4, 4, 1), (-3, 5, 1),
        [([(-4, -1), (-1, 2)], "closed", "open"),
         ((lambda x: x * x - 1, -1, 2), "closed", "open"),
         ([(2, -2), (4, -2)], "closed", "arrow")])

    def avc(q):
        return 0.004 * q * q / 3 - 0.12 * q + 7.6
    figs["cost_curves"] = F.curve(
        "A firm's cost curves", "Quantity (units)", "Cost ($ per unit)", (0, 100, 20), (0, 20, 4),
        [("MC", lambda q: 0.004 * (q - 30) ** 2 + 4),
         ("ATC", lambda q: avc(q) + 120 / q, {"domain": (5, 100)}),
         ("AVC", avc)])

    figs["sine"] = F.curve(
        "y = sin x", "x", "y",
        F.axis(0, 2 * math.pi, ticks=[0, (math.pi / 2, "π/2"), (math.pi, "π"), (3 * math.pi / 2, "3π/2"),
                                      (2 * math.pi, "2π")]),
        F.axis(-1, 1, ticks=[(-1, "−1"), (-0.5, "−½"), 0, (0.5, "½"), 1]),
        [("", math.sin)])

    figs["hyperbola"] = F.curve(
        "y = 4/x", "x", "y", (-6, 6, 2), (-6, 6, 2),
        [("", lambda x: 4 / x, {"arrows": "both"})],
        points=[F.point(2, 2, "P"), F.point(-4, -1, "Q")])

    figs["surplus"] = F.graph(
        "Supply and demand in one market", "Quantity (units)", "Price ($)", (0, 100, 20), (0, 20, 4),
        lines=[F.line("D", [(0, 18), (90, 0)]), F.line("S", [(0, 2), (90, 20)])],
        regions=[F.area([(0, 18), (40, 10), (0, 10)], label="CS"),
                 F.area([(0, 2), (40, 10), (0, 10)], label="PS", hatch=True)],
        points=[F.point(40, 10, "E")], guides=[{"x": 40, "y": 10}])

    figs["between"] = F.curve(
        "Two curves", "x", "y", (0, 6, 1), (0, 10, 2),
        [("f", [(0, 1), (2, 5), (4, 8), (6, 9)]), ("g", [(0, 1), (2, 2), (4, 4), (6, 9)])],
        regions=[F.between("f", "g", 0, 6, label="R")])

    figs["line_graph"] = F.line_graph(
        "Fish counted in two ponds", "Year", "Fish", F.axis(2019, 2024, 1), (0, 60, 10),
        [("North pond", [(2019, 12), (2020, 20), (2021, 34), (2022, 41), (2023, 47), (2024, 50)]),
         ("South pond", [(2019, 44), (2020, 40), (2021, 31), (2022, 24), (2023, 22), (2024, 15)])])

    figs["scatter"] = F.scatter_plot(
        "Hours of study and test score", "Hours", "Score", (0, 10, 2), (40, 100, 10),
        [(1, 52), (2, 55), (3, 61), (4, 60), (5, 70), (6, 72), (7, 80), (8, 79), (9, 90)],
        fit=("Fit", [(0, 46), (10, 92)]))

    figs["histogram"] = F.histogram(
        "Lengths of 40 leaves", "Length (cm)", "Number of leaves", [4, 6, 8, 10, 12, 14, 16], [2, 5, 11, 13, 6, 3])

    figs["bars"] = F.bar_chart(
        "Books borrowed in one week", "", "Books", ["Mon", "Tue", "Wed", "Thu", "Fri"], [14, 9, 17, 12, 21],
        show_values=True)

    figs["grouped_bars"] = F.bar_chart(
        "Crop yield on three farms", "Farm", "Yield (tonnes)", ["Hill Farm", "Low Meadow", "Riverside"],
        [("2022", [30, 45, 38]), ("2023", [36, 41, 52]), ("2024", [28, 50, 47])])

    figs["dot_plot"] = F.dot_plot(
        "Goals scored in 20 matches", "Goals", [0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 3, 4, 4, 5, 5, 7], (0, 8, 1))

    figs["boxplots"] = F.boxplot(
        "Test scores in three classes", "Score",
        [("Class A", (52, 61, 70, 78, 91)), ("Class B", (48, 66, 72, 75, 84), [30]), ("Class C", (60, 64, 69, 82, 96))],
        (30, 100, 10))

    # a graph written the way released content writes it: every original key
    figs["classic"] = {
        "kind": "graph", "caption": "A market with a price ceiling", "x_label": "Quantity (units)", "y_label": "Price ($)",
        "x_max": 100, "y_max": 20, "x_ticks": [0, 20, 40, 60, 80, 100], "y_ticks": [0, 4, 8, 12, 16, 20],
        "lines": [{"label": "D", "points": [[0, 14], [100, 4]]},
                  {"label": "S", "points": [[0, 6], [100, 16]], "dashed": True},
                  {"label": "MR", "points": [[0, 14], [70, 0]], "label_at": "end"}],
        "points": [{"x": 40, "y": 10, "label": "E"}], "guides": [{"x": 40, "y": 10}],
        "hlines": [{"y": 8, "label": "Cap"}], "vlines": [{"x": 80, "label": "Q*"}],
        "alt": "D runs from (0, 14) to (100, 4). S runs from (0, 6) to (100, 16). MR runs from (0, 14) to (70, 0). "
               "A dashed horizontal line marks Cap at 8. A dashed vertical line marks Q* at 80. Point E is at (40, 10).",
    }

    # ----------------------------------------------------------------------- diagrams
    figs["free_body"] = F.free_body(
        [("N", 90, 2), ("mg", 270, 2), ("F", 0, 3), ("f", 180, 1)], body="2 kg", surface="floor",
        caption="Forces on a crate pulled along a floor")

    figs["free_body_incline"] = F.free_body(
        [("N", 120, 1.7), ("mg", 270, 2), ("f", 30, 1)], surface=30, caption="A block at rest on a ramp")

    figs["circuit"] = F.circuit(
        [("resistor", "R1 = 4 Ω"), F.parallel(("resistor", "R2 = 6 Ω"), ("resistor", "R3 = 3 Ω"))],
        source=("battery", "12 V"), bottom=[("switch", "S", {"closed": True}), ("ammeter", "")],
        caption="A circuit with one battery")

    figs["circuit_bulbs"] = F.circuit(
        [("bulb", "X"), F.parallel([("bulb", "Y"), ("switch", "S")], ("capacitor", "C"), ("voltmeter", ""))],
        source=("battery", "9 V"))

    figs["food_web"] = F.food_web(
        [["Grass", "Oak tree"], ["Grasshopper", "Rabbit", "Squirrel"], ["Shrew", "Fox"], ["Hawk"]],
        [("Grass", "Grasshopper"), ("Grass", "Rabbit"), ("Oak tree", "Squirrel"), ("Grasshopper", "Shrew"),
         ("Rabbit", "Fox"), ("Squirrel", "Fox"), ("Shrew", "Hawk"), ("Rabbit", "Hawk"), ("Squirrel", "Hawk")],
        caption="A woodland food web")

    figs["cycle"] = F.cycle(
        ["Carbon dioxide in the air", "Animals", "Dead matter and soil", "Plants"],
        [("Carbon dioxide in the air", "Plants", "photosynthesis"), ("Plants", "Carbon dioxide in the air", "respiration"),
         ("Plants", "Animals", "feeding", {"label_t": 0.74}), ("Animals", "Carbon dioxide in the air", "respiration"),
         ("Animals", "Dead matter and soil", "death and waste"), ("Plants", "Dead matter and soil", "death"),
         ("Dead matter and soil", "Carbon dioxide in the air", "decay", {"label_t": 0.3})],
        caption="Part of the carbon cycle")

    figs["cycle_grid"] = F.cycle(
        ["Households", "Firms"],
        [("Households", "Firms", "spending on goods"), ("Firms", "Households", "wages and rent")],
        caption="A circular flow")

    figs["soil"] = F.layers(
        [("O horizon", "leaf litter, humus"), ("A horizon", "topsoil"), ("E horizon", "leached layer"),
         ("B horizon", "subsoil"), ("C horizon", "broken rock"), ("R horizon", "bedrock")],
        top="Surface", caption="Horizons of a soil profile")

    figs["atmosphere"] = F.layers(
        [("Thermosphere", "85 to 600 km"), ("Mesosphere", "50 to 85 km"), ("Stratosphere", "about 12 to 50 km"),
         ("Troposphere", "0 to about 12 km")],
        bottom="Earth's surface", caption="Layers of the atmosphere")

    figs["pyramid"] = F.layers(
        [("Tertiary consumers", "10 kJ"), ("Secondary consumers", "100 kJ"), ("Primary consumers", "1,000 kJ"),
         ("Producers", "10,000 kJ")],
        shape="pyramid", caption="Energy at each trophic level")

    figs["cladogram"] = F.tree(
        F.node("", F.node("Lamprey"),
               F.node("", F.node("Shark"),
                      F.node("", F.node("Frog"),
                             F.node("", F.node("Lizard"), F.node("Mouse", edge="hair"), edge="amniotic egg"),
                             edge="four limbs"),
                      edge="jaws")),
        style="cladogram", caption="A cladogram of five vertebrates")

    figs["probability_tree"] = F.tree(
        F.node("", F.node("Rain", F.node("Late", edge="0.4"), F.node("On time", edge="0.6"), edge="0.3"),
               F.node("No rain", F.node("Late", edge="0.1"), F.node("On time", edge="0.9"), edge="0.7")),
        caption="Weather and the morning bus")

    figs["pedigree"] = F.pedigree(
        [[("a", "M"), ("b", "F", "affected")],
         [("c", "F"), ("d", "M", "affected"), ("e", "F", "carrier"), ("f", "M")],
         [("g", "M", "affected"), ("h", "F"), ("i", "M")]],
        [("a", "b", ["c", "d", "e"]), ("e", "f", ["g", "h", "i"])],
        caption="A trait in three generations of a family")

    figs["venn"] = F.venn(("Plays a sport", "Plays an instrument"), {"A": "14", "AB": "6", "B": "9", "outside": "3"},
                          caption="Activities of 32 students")

    figs["venn3"] = F.venn(("Art", "Band", "Chess"),
                           {"A": "11", "B": "8", "C": "9", "AB": "4", "AC": "2", "BC": "3", "ABC": "1", "outside": "5"},
                           caption="Clubs joined by 43 students")

    figs["network"] = F.network(
        ["A", "B", "C", "D", "E"],
        [("A", "B", 4), ("B", "C", 3), ("C", "D", 6), ("D", "E", 2), ("E", "A", 5), ("B", "E", 1)],
        caption="Travel times between five towns (hours)")

    figs["flowchart"] = F.flowchart(
        [("s", "start", "Start"), ("in", "io", "Input n"), ("q", "decision", "n > 0?"), ("p", "process", "Display n"),
         ("d", "process", "Subtract 1 from n"), ("e", "end", "Stop")],
        [("s", "in"), ("in", "q"), ("q", "p", "yes"), ("p", "d"), ("d", "q"), ("q", "e", "no")],
        columns={"e": (1, 2)}, caption="A counting procedure")

    figs["rings"] = F.rings(
        ["Central business district", "Zone of transition", "Working-class homes", "Better residences", "Commuter zone"],
        caption="The concentric zone model of a city")

    figs["sectors"] = F.sectors(
        [("Coal", 30), ("Natural gas", 25), ("Nuclear", 20), ("Hydroelectric", 15), ("Wind and solar", 10)],
        caption="Electricity in one country, by source")

    figs["sector_model"] = F.sectors(
        [("Industry", 60), ("Lower-income homes", 90), ("Middle-income homes", 150), ("Higher-income homes", 60)],
        center="CBD", percent=False, caption="A sector model of a city")

    figs["particles"] = F.particles(
        [("Solid", {"water": 20}, "grid"), ("Liquid", {"water": 20}, "bottom"), ("Gas", {"water": 20})],
        caption="The same substance in three states")

    figs["particles_mix"] = F.particles(
        [("Before", {"hydrogen": 8, "oxygen": 4}), ("After", {"water": 8})], seed=4,
        caption="Particles before and after a reaction")

    # a diagram put together by hand from single elements
    figs["elements"] = F.diagram(
        [F.rect(8, 8, 90, 40, "rect", fill="accent"), F.rect(106, 8, 90, 40, "rounded", r=12, fill="teal"),
         F.ellipse(250, 28, 42, 20, "ellipse", fill="amber"), F.circle(40, 92, 26, "circle", fill="rose"),
         F.polygon([(96, 118), (130, 66), (164, 118)], "poly", fill="muted"),
         F.wedge(206, 116, 40, 10, 100, "wedge", fill="accent"), F.arc(206, 116, 46, 10, 100, "100°", heads="end"),
         F.arrow((14, 150), (120, 150), "arrow"), F.arrow((140, 166), (286, 140), "curved", bend=14, heads="both"),
         F.segment((14, 176), (120, 176), dashed=True), F.polyline([(140, 190), (180, 176), (220, 192), (286, 178)], smooth=True),
         F.band(204, 26, "band", note="note", fill="teal"),
         F.text(44, 250, "text label"), F.text(292, 250, "small, right-aligned", anchor="end", size="s", weight="normal"),
         F.dots([(104, 246), (116, 252), (125, 242)], r=4), F.dots([(144, 246), (155, 252)], r=4, fill="ink", hollow=True),
         F.resistor((10, 290), (70, 290), "R"), F.battery((82, 290), (142, 290), "9 V"),
         F.capacitor((154, 290), (214, 290), "C"), F.switch((226, 290), (290, 290), "S"),
         F.bulb((10, 336), (70, 336), "bulb"), F.ammeter((82, 336), (142, 336)), F.voltmeter((154, 336), (214, 336)),
         F.force((240, 350), 60, 34, "F"),
         F.male(30, 384, label="1"), F.female(70, 384, filled=True, label="2"), F.male(110, 384, half=True, label="3"),
         F.female(150, 384, half=True, label="4")],
        alt="A sample of every diagram element: shapes, arrows, a band, text, particles, circuit symbols, a force arrow "
            "and pedigree symbols.",
        height=410, caption="Every diagram element")

    # a map: a diagram of outlines shaded in three classes, with a key (content_gen/map_figures.py)
    import random
    from content_gen import map_figures
    figs["map"] = map_figures._choropleth(random.Random(7), [2, 0, 1, 1, 2, 0])[-1]
    return figs


def main():
    figs = demo()
    for name, fig in figs.items():
        errors = F.validate(fig)
        if errors:
            raise SystemExit(f"{name}: {errors}")
    text = json.dumps(figs, ensure_ascii=False, indent=1, sort_keys=False) + "\n"
    JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(text, encoding="utf-8")
    compact = json.dumps(figs, ensure_ascii=False, separators=(",", ":"))
    assert "'''" not in compact
    DART_OUT.write_text(
        "// Generated by tools/make_figures_demo.py. Do not edit by hand.\n"
        "//\n"
        "// One figure of every type (the same data as\n"
        "// test/fixtures/figures_demo.json), for the on-device test.\n"
        "const figuresDemoJson =\n"
        f"    r'''{compact}''';\n", encoding="utf-8")
    print(f"{len(figs)} figures -> {JSON_OUT.relative_to(ROOT)}, {DART_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
