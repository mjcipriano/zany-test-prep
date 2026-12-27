"""Maps of the past (content_gen/history_maps.py): drawn whole, described without giving a letter away, and right.

Run from the repo root:  python3 -m unittest tools.tests.test_history_maps

``CITIES`` is a second copy of the facts, made apart from the outlines: for each map, cities and the state that held them
at that date, from the Wikipedia articles listed in docs/fact-checks/v320-images.md. Each city must fall inside its state.
"""
from __future__ import annotations

import json
import math
import random
import unittest

from tools.tests import helpers
from content_gen import figures as F, history_maps as M

CITIES = {
    "europe_1815": {
        "United Kingdom": [("London", -0.4, 51.5), ("Dublin", -6.6, 53.3), ("Edinburgh", -3.3, 55.8)],
        "France": [("Paris", 2.3, 48.9), ("Strasbourg", 7.5, 48.5), ("Ajaccio, inland", 9.0, 42.1), ("Lille", 3.0, 50.5)],
        "Spain": [("Madrid", -3.7, 40.4), ("Barcelona, inland", 1.8, 41.6)], "Portugal": [("Lisbon, inland", -8.6, 39.0), ("Porto, inland", -8.2, 41.2)],
        "Netherlands": [("Utrecht", 5.1, 52.1), ("Brussels", 4.4, 50.8), ("Liège", 5.5, 50.6)],
        "Denmark": [("Aarhus, inland", 9.6, 56.2), ("Kiel, inland", 9.8, 54.3)],
        "Sweden-Norway": [("Stockholm, inland", 17.0, 59.4), ("Christiania", 10.5, 60.1), ("Bergen, inland", 6.3, 60.5)],
        "Russia": [("Warsaw", 21.0, 52.2), ("Vilnius", 25.3, 54.7), ("Helsinki, inland", 25.0, 60.6), ("Kiev", 30.5, 50.4), ("Chisinau", 28.8, 47.0)],
        "Prussia": [("Berlin", 13.4, 52.5), ("Cologne", 6.95, 50.94), ("Posen", 16.9, 52.4), ("Königsberg, inland", 20.8, 54.6), ("Breslau", 17.0, 51.1)],
        "Austria": [("Vienna", 16.4, 48.2), ("Budapest", 19.0, 47.5), ("Prague", 14.4, 50.1), ("Milan", 9.4, 45.5), ("Verona", 11.0, 45.4), ("Lemberg", 24.0, 49.8),
                    ("Innsbruck", 11.4, 47.2), ("Klausenburg", 23.6, 46.8)],
        "Smaller German states": [("Munich", 11.6, 48.1), ("Hanover", 9.7, 52.4), ("Dresden", 13.7, 51.0), ("Stuttgart", 9.2, 48.8), ("Schwerin", 11.4, 53.6)],
        "Switzerland": [("Bern", 7.5, 46.95), ("Zürich", 8.5, 47.3)], "Sardinia": [("Turin", 7.7, 45.1), ("Chambéry", 5.95, 45.5), ("Genoa, inland", 8.8, 44.6)],
        "Papal States": [("Rome, inland", 12.6, 42.0), ("Ancona, inland", 13.2, 43.4), ("Bologna", 11.45, 44.5)], "Two Sicilies": [("Naples, inland", 14.6, 41.0), ("Palermo, inland", 13.6, 37.8)],
        "Italian duchies": [("Florence", 11.2, 43.8), ("Parma", 10.2, 44.75)],
        "Ottoman Empire": [("Edirne", 26.6, 41.6), ("Belgrade, south of", 20.5, 44.3), ("Athens, inland", 23.4, 38.3), ("Bucharest", 26.1, 44.4), ("Iași", 27.5, 47.1), ("Sarajevo", 18.4, 43.9), ("Ankara", 32.9, 39.9)]},
    "africa_1914": {
        "France": [("Algiers, inland", 3.0, 36.4), ("Dakar, inland", -16.0, 14.8), ("Timbuktu", -3.0, 16.8), ("Fez", -5.0, 34.0), ("Tunis, inland", 9.8, 36.6),
                   ("Brazzaville, north of", 15.2, -3.9), ("Fort-Lamy, east of", 15.6, 12.1), ("Antananarivo", 47.5, -18.9), ("Abidjan, inland", -4.5, 6.0), ("Porto-Novo, inland", 2.3, 7.5)],
        "Britain": [("Cairo", 31.2, 30.1), ("Khartoum", 32.5, 15.6), ("Lagos, inland", 4.0, 7.2), ("Kano", 8.5, 12.0), ("Kumasi", -1.6, 6.7), ("Nairobi", 36.8, -1.3),
                    ("Kampala", 32.2, 0.4), ("Salisbury", 31.0, -17.8), ("Johannesburg", 28.0, -26.2), ("Cape Town, inland", 19.4, -33.5), ("Freetown, inland", -12.2, 8.4), ("Mafeking", 25.6, -25.6)],
        "Germany": [("Windhoek", 17.1, -22.6), ("Dar es Salaam, inland", 38.6, -6.9), ("Yaoundé", 11.5, 3.9), ("Kigali", 30.1, -2.0), ("Lomé, inland", 1.1, 6.9)],
        "Portugal": [("Luanda, inland", 14.0, -9.2), ("Beira, inland", 34.0, -19.3), ("Bissau, inland", -14.9, 12.2)],
        "Belgium": [("Léopoldville, east of", 15.8, -4.7), ("Stanleyville", 25.2, 0.5), ("Élisabethville", 27.4, -11.5)],
        "Italy": [("Tripoli, inland", 13.2, 32.5), ("Benghazi, inland", 20.6, 31.9), ("Asmara", 38.9, 15.35), ("Mogadishu, inland", 45.0, 2.4)],
        "Spain": [("Villa Cisneros, inland", -15.0, 23.8)], "Ethiopia": [("Addis Ababa", 38.7, 9.0), ("Harar", 42.1, 9.3)], "Liberia": [("Gbarnga", -9.4, 7.0)]},
    "khanates_1300": {
        "Yuan dynasty": [("Beijing", 116.0, 40.1), ("Karakorum", 102.8, 47.2), ("Hangzhou, inland", 119.4, 30.0), ("Lhasa", 91.1, 29.9), ("Kunming", 102.7, 25.2)],
        "Golden Horde": [("Sarai", 47.4, 47.6), ("Bolghar", 49.1, 54.9), ("Azov, inland", 40.5, 47.6)],
        "Ilkhanate": [("Tabriz", 46.3, 38.1), ("Baghdad", 44.4, 33.3), ("Isfahan", 51.7, 32.7), ("Merv", 61.9, 37.5), ("Konya", 32.8, 38.2)],
        "Chagatai Khanate": [("Samarkand", 67.0, 39.8), ("Almaliq", 80.5, 44.2), ("Kashgar", 76.0, 39.5)],
        "Other lands": [("Delhi", 77.2, 28.6), ("Cairo", 31.2, 29.9), ("Novgorod", 31.3, 58.5), ("Smolensk", 32.0, 54.8), ("Rostov", 39.4, 57.2), ("Kyoto, east of", 136.6, 35.6)]},
}


def on_canvas(m, lon, lat):
    v = m["view"]
    if "plate" in v:
        x, y = lon * v["plate"], -lat
    else:
        p1, p2, p0, l0 = map(math.radians, v["albers"])
        n = (math.sin(p1) + math.sin(p2)) / 2
        c = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
        rho = lambda p: math.sqrt(c - 2 * n * math.sin(p)) / n
        r, t = rho(math.radians(lat)), n * (math.radians(lon) - l0)
        x, y = math.degrees(r * math.sin(t)), -math.degrees(rho(p0) - r * math.cos(t))
    return (x - v["x0"]) * v["k"], (y - v["y0"]) * v["k"]


def inside(p, ring):
    x, y = p
    odd = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) / (y2 - y1) * (x2 - x1):
            odd = not odd
    return odd


def area(ring):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2


def holder(m, p):
    """The state drawn at a point: the smallest outline around it (a small state inside a large one is drawn on top)."""
    found = [(area(r), u) for u, rings in m["units"].items() for r in rings if inside(p, r)]
    return min(found)[1] if found else None


class HistoryMapTests(unittest.TestCase):
    def test_every_map_is_checked_and_has_a_function(self):
        self.assertEqual(set(CITIES), set(M.MAPS))
        for name in M.MAPS:
            self.assertTrue(callable(getattr(M, name)), name)
            self.assertEqual(M.places(getattr(M, name))[1], [u for u in M.MAPS[name]["units"] if u != "Other lands"])

    def test_cities_lie_in_the_right_state(self):
        for name, states in CITIES.items():
            m = M.MAPS[name]
            self.assertEqual(set(states), set(m["units"]), f"{name}: a state without a check")
            for state, cities in states.items():
                for city, lon, lat in cities:
                    with self.subTest(map=name, city=city):
                        self.assertEqual(holder(m, on_canvas(m, lon, lat)), state)

    def test_letters_and_names_stand_on_their_states(self):
        for name, m in M.MAPS.items():
            on = M._BY_NAME[name]
            for place, p in m["spots"].items():
                self.assertEqual(holder(m, p), on.state(place), f"{name}: the letter for {place}")
            for state, (words, x, y, *beside) in m["labels"].items():
                if not beside:
                    self.assertEqual(holder(m, (x, y)), state, f"{name}: the name of {state}")
                half = max(F.text_width(w, 9.5, False) for w in words.split("\n")) / 2
                self.assertTrue(half - 1 <= x <= m["width"] - half + 1 and 6 <= y <= m["height"] - 4, f"{name}: the name of {state} leaves the map")
            for state, more in m["again"].items():
                for _, x, y in more:
                    self.assertEqual(holder(m, (x, y)), state, f"{name}: a second name of {state}")

    def test_states_do_not_overlap(self):
        for name, m in M.MAPS.items():
            rng = random.Random(name)
            twice = land = 0
            for _ in range(3000):
                p = (rng.uniform(0, m["width"]), rng.uniform(0, m["height"]))
                n = sum(any(inside(p, r) for r in rings) for u, rings in m["units"].items() if u != "Other lands")
                land += n > 0
                twice += n > 1
            self.assertGreater(land, 600, name)
            self.assertLess(twice, 0.03 * land, f"{name}: outlines of two states lie on each other")

    def test_figures_are_sound_and_fit_the_bundle(self):
        for name in M.MAPS:
            draw = getattr(M, name)
            spots, states = M.places(draw)
            for options in ({}, {"names": False, "letters": dict(zip("ABCD", spots))}, {"shade": {states[0]: 2, states[1]: 1}, "key": {2: "One", 1: "Two", 0: "Others"}}):
                fig = draw(**options)
                self.assertEqual(F.validate(fig), [], name)
                self.assertLess(len(json.dumps(fig, ensure_ascii=False, separators=(",", ":"))), 45 * 1024, name)

    def test_the_description_does_not_name_a_lettered_or_unnamed_state(self):
        for name in M.MAPS:
            draw = getattr(M, name)
            m = M._BY_NAME[name]
            for place in m.places:
                fig = draw(letters={"A": place}, names=False)
                self.assertTrue(fig["alt"].startswith("A is on "), name)
                for word in {place, m.state(place)}:
                    self.assertNotIn(word, fig["alt"].replace(fig["caption"], ""), f"{name}: the letter on {place}")
                usual = draw(letters={"A": place})
                self.assertNotIn(m.labels.get(m.state(place), ["-"])[0], [e.get("text") for e in usual["elements"]], f"{name}: {place} is named beside its letter")
            self.assertEqual(len(set(m.where.values())), len(m.where), f"{name}: two places described alike")

    def test_shading_is_in_the_description(self):
        fig = M.europe_1815(shade={"Prussia": 2, "France": 1}, key={2: "Gained", 1: "Lost"}, letters={"A": "Prussia"})
        self.assertIn("A is on a state in two separate parts", fig["alt"])
        self.assertIn("(solid)", fig["alt"])
        self.assertIn("Solid (Gained): the state marked A.", fig["alt"])
        self.assertIn("Striped (Lost): France.", fig["alt"])

    def test_wrong_names_are_refused(self):
        for bad in ({"letters": {"A": "Atlantis"}}, {"shade": ["Atlantis"], "key": {2: "x"}}, {"shade": ["France"]}, {"names": ["Switzerland"]},
                    {"letters": {"A": "France", "B": "France"}}):
            with self.assertRaises(ValueError):
                M.europe_1815(**bad)

    def test_the_preview_fixture_is_current(self):
        made = json.loads((helpers.ROOT / "test" / "fixtures" / "history_maps.json").read_text())
        self.assertEqual({e["name"]: e["figure"] for e in made}, {n + s: f for n in M.MAPS for s, f in
                         zip(("", "_shaded"), [e["figure"] for e in made if e["name"] in (n, n + "_shaded")])})
        for e in made:
            if e["name"] in M.MAPS:
                self.assertEqual(e["figure"], json.loads(json.dumps(getattr(M, e["name"])())), "run python3 tools/audit/history_maps.py")


if __name__ == "__main__":
    unittest.main()
