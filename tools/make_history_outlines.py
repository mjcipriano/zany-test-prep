#!/usr/bin/env python3
"""Outlines of past states for the history maps (content_gen/history_maps.py).

    python3 tools/make_history_outlines.py cliopatria.geojson ne_50m_land.geojson [--only europe_1815 ...]

(needs shapely 2.1 or later; the generators and the app do not.)

Two sources:

* Cliopatria, the borders of past states by year (Seshat Global History Databank, CC BY 4.0,
  github.com/Seshat-Global-History-Databank/cliopatria; Bennett and others, Scientific Data 12, 247, 2025).
  The outlines written here are changed: joined, corrected as noted at each map, simplified.
* Natural Earth 1:50m land (public domain, naturalearthdata.com) for the coasts. Cliopatria's own coasts are
  traced from pictures and step like a stair, so each state here is a part of Natural Earth's land: what
  Cliopatria gives it, and any strip of coast it leaves out that is nearer to it than to another state.

For each map in ``MAPS``: the frame, the projection, and ``units``, which says which Cliopatria records make
each state; ``give`` corrects them; ``spots`` is where a letter may stand and ``labels`` where a name does ("sea": beside its state,
not on it). States share their borders point for point after simplification (shapely's coverage_simplify).
Everything a question can turn on was checked against a second source: docs/fact-checks/v320-images.md.
The output, tools/content_gen/data/history_outlines.json, is committed.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import shapely
from shapely.affinity import affine_transform
from shapely.geometry import MultiPolygon, box, shape
from shapely.ops import unary_union

OUT = Path(__file__).resolve().parent / "content_gen" / "data" / "history_outlines.json"
W = 300.0
SOURCE = ("Borders: Cliopatria, Seshat Global History Databank (Bennett and others, Scientific Data 12, 247, 2025), CC BY 4.0, "
          "changed: joined, corrected and simplified. Coasts: Natural Earth (public domain).")


def plate(w, e, s, n):
    """East-west distances scaled by the cosine of the frame's middle latitude."""
    k = math.cos(math.radians((s + n) / 2))
    return lambda lon, lat: (lon * k, -lat)


def albers(p1, p2, lat0, lon0):
    """Equal-area conic, for a frame so wide that a grid of squares would stretch its north."""
    p1, p2, p0, l0 = (math.radians(v) for v in (p1, p2, lat0, lon0))
    n = (math.sin(p1) + math.sin(p2)) / 2
    c = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho = lambda lat: math.sqrt(max(c - 2 * n * math.sin(lat), 0)) / n

    def to(lon, lat):
        theta, r = n * (math.radians(lon) - l0), rho(math.radians(lat))
        return math.degrees(r * math.sin(theta)), -math.degrees(rho(p0) - r * math.cos(theta))
    return to


class R:
    """Records to take: ``R("Name", ...)`` in the map's own year, ``year`` for another, ``only`` a box
    (west, south, east, north) to take the part inside, ``but`` boxes to leave out."""

    def __init__(self, *names, year=None, only=None, but=()):
        self.names, self.year, self.only, self.but = names, year, only, but


NORTH_AFRICA = [(-12.0, 30.0, -1.0, 35.97), (-1.0, 30.0, 12.0, 37.45)]      # not drawn on the maps of Europe
AFRICA = [(-26, -37), (52, -37), (52, 12.4), (43.4, 12.3), (42.4, 13.6), (39.8, 17.5), (37.5, 21), (34.9, 27.6), (34.62, 28.2), (34.95, 29.5),
          (34.25, 31.4), (32, 33.4), (12, 34.5), (11.35, 37.6), (8, 38), (-1.5, 36.1), (-5.3, 35.98), (-7, 35.95), (-26, 36)]
EUROPE = (-10.8, 36.0, 35.4, 62.0)
GERMANY = 1840                         # the German states kept their borders of 1815 until 1866; the file has them best in 1840
MAPS = {
    "europe_1815": {
        "title": "Europe in 1815", "year": 1815, "frame": EUROPE, "tol": 1.0, "least": 5.0,
        "without": NORTH_AFRICA,
        "units": {
            "United Kingdom": [R("United Kingdom")],
            "France": [R("Bourbon Kingdom of France")],
            "Spain": [R("Kingdom of Spain")],
            "Portugal": [R("Kingdom of Portugal")],
            "Netherlands": [R("Netherlands")],
            "Denmark": [R("Denmark")],
            "Sweden-Norway": [R("United Kingdoms of Sweden and Norway")],
            "Russia": [R("Russian Empire")],
            # The file calls Prussia "German Confederation" and draws it with Hanover in 1815, without it from 1840.
            "Prussia": [R("German Confederation", year=GERMANY)],
            # Tuscany is drawn as Austrian land: it was a state of its own under a Habsburg duke.
            "Austria": [R("Austrian Empire", but=[(9.5, 42.0, 12.5, 44.35)])],
            "Italian duchies": [R("Austrian Empire", only=(9.5, 42.0, 12.5, 44.35)), R("Grand Duchy of Tuscany", "Duchy of Parma and Piacenza",
                                                                                      "Duchy of Modena and Reggio")],
            "Smaller German states": [R("Kingdom of Bavaria", "Kingdom of Hanover", "Kingdom of Saxony", "Kingdom of Württemberg",
                                        "Grand Duchy of Baden", "Electorate of Hesse", "Duchy of Mecklenburg", "Grand Duchy of Hesse",
                                        "Duchy of Nassau", "Duchy of Brunswick", "Duchy of Oldenburg", "Grand Duchy of Saxe-Weimar-Eisenach",
                                        "Saxe-Coburg and Gotha", "Free City of Lübeck", "Principality of Reuss-Gera", "Saxe-Altenburg",
                                        "Duchy of Anhalt", "Free City of Hamburg", "Schwarzburg-Rudolstadt",
                                        "Principality of Hohenzollern-Sigmaringen", "Principality of Waldeck and Pyrmont",
                                        "Principality of Lippe", "Free City of Bremen", "Free City of Frankfurt", "Principality of Lippe", year=GERMANY)],
            "Switzerland": [R("Swiss Confederation"), R("Kingdom of Prussia", year=GERMANY)],       # Neuchâtel, a canton under Prussia's king
            "Sardinia": [R("Kingdom of Sardinia", "Kingdom of Monaco")],
            "Papal States": [R("Papal States")],
            "Two Sicilies": [R("Kingdom of the Two Sicilies")],
            # Serbia, Moldavia and Wallachia governed themselves but were the sultan's vassals.
            "Ottoman Empire": [R("Ottoman Empire", "Principality of Serbia", "Principality of Wallachia", "Principality of Moldavia")],
        },
        # Kraków was a free city; it is too small to draw and is given to neither neighbor's shading: it joins the nearest outline.
        "spots": {"United Kingdom": (-1.5, 52.7), "France": (2.3, 46.9), "Spain": (-3.8, 40.2), "Portugal": (-8.0, 39.6), "Netherlands": (5.0, 51.6),
                  "Denmark": (9.2, 56.0), "Sweden-Norway": (13.5, 61.5), "Russia": (33.0, 55.5), "Prussia": (16.6, 52.9), "Austria": (17.5, 47.6),
                  "Smaller German states": (11.3, 48.9), "Switzerland": (8.2, 46.8), "Sardinia": (7.9, 44.8), "Papal States": (12.8, 42.8),
                  "Two Sicilies": (15.7, 40.6), "Ottoman Empire": (30.5, 39.2), "Italian duchies": (11.2, 43.4)},
        "labels": {"United Kingdom": ("United\nKingdom", -1.5, 52.4), "France": ("France", 2.2, 46.9), "Spain": ("Spain", -3.6, 40.2),
                   "Portugal": ("Portugal", -7.7, 35.95, "sea"), "Netherlands": ("Netherlands", 3.8, 54.7, "sea"), "Denmark": ("Denmark", 4.5, 56.8, "sea"),
                   "Sweden-Norway": ("Sweden-\nNorway", 12.6, 60.3), "Russia": ("Russia", 30.5, 55.5), "Prussia": ("Prussia", 17.0, 53.3),
                   "Austria": ("Austrian Empire", 18.3, 47.7), "Smaller German states": ("German\nstates", 11.3, 49.6),
                   "Sardinia": ("Sardinia", 5.0, 40.9, "sea"), "Two Sicilies": ("Two\nSicilies", 18.2, 36.8, "sea"),
                   "Ottoman Empire": ("Ottoman\nEmpire", 30.8, 39.2)},
        "again": {"Prussia": [("Pr.", 6.9, 51.3)]},
    },
    "africa_1914": {
        "title": "Africa in 1914", "year": 1914, "frame": (-19.0, 53.0, -36.0, 38.5), "tol": 1.0, "least": 5.0, "within": AFRICA,
        "units": {
            "France": [R("French Africa")],
            # The file calls Nigeria and Gambia "British Gold Coast" too. Egypt was occupied by Britain from 1882 and a protectorate from
            # December 1914; the Sudan was ruled with Egypt.
            "Britain": [R("British Africa", "British Gold Coast"), R("British Empire", only=(-20.0, -36.0, 52.5, 32.0))],
            "Germany": [R("German Africa")],
            "Portugal": [R("Portuguese Republic", only=(-26.0, -36.0, 45.0, 20.0))],
            "Belgium": [R("Belgian Congo")],
            "Italy": [R("Italian Africa")],
            "Spain": [R("Kingdom of Spain", only=(-19.0, -3.0, 12.0, 35.95))],
            "Ethiopia": [R("Ethiopian Empire")],
            "Liberia": [R("Republic of Liberia")],
        },
        # Corrections (docs/fact-checks/v320-images.md): the file gives Britain the east of Libya, Italy the land west of
        # the Juba River, which was British until 1925, and Belgium a strip west of the Congo and Ubangi rivers.
        "give": [("Britain", "Italy", [(16, 23.4), (18.95, 22), (25, 22), (25, 29.2), (24.75, 30.2), (24.95, 30.7), (24.9, 31.3), (25.15, 31.7), (16, 31.7)]),
                 ("Italy", "Britain", [(40.9, 4.0), (40.9, -1.8), (41.6, -1.9), (42.65, -0.3), (42.6, 0.6), (42.3, 2.3), (42.07, 4.2)]),
                 ("Belgium", "France", [(18.62, 3.5), (18.5, 2.6), (18.1, 2.2), (18.05, 1.5), (17.9, 1.0), (17.85, 0.4), (17.72, -0.5), (17.3, -1.0),
                                        (16.9, -1.25), (16.6, -1.75), (16.2, -2.3), (15.5, -2.3), (15.5, 3.5)])],
        # one place for each territory large enough to hold a letter
        "spots": {"French West Africa": (0.0, 18.0), "Algeria": (2.5, 29.5), "Morocco": (-6.0, 32.2), "French Equatorial Africa": (18.5, 14.5), "Madagascar": (46.6, -19.5),
                  "Egypt": (29.5, 26.5), "Sudan": (30.0, 15.5), "Nigeria": (7.8, 9.3), "British East Africa": (37.6, 0.8), "Gold Coast": (-1.2, 7.4),
                  "Rhodesia": (28.0, -16.0), "Union of South Africa": (23.5, -30.5), "Cameroon": (13.2, 5.6), "German East Africa": (34.6, -6.4),
                  "German South West Africa": (17.0, -22.6), "Angola": (17.6, -12.4), "Mozambique": (37.2, -14.6), "Belgian Congo": (23.4, -3.2),
                  "Libya": (17.0, 27.4), "Italian Somaliland": (46.0, 3.7), "Spanish Sahara": (-13.6, 24.6), "Ethiopia": (39.6, 8.6), "Liberia": (-9.3, 6.4)},
        "labels": {"France": ("French", -0.5, 19.3), "Britain": ("British", 29.5, 21.5), "Germany": ("German", 34.6, -6.4), "Portugal": ("Portuguese", 17.6, -12.4),
                   "Belgium": ("Belgian", 23.4, -3.0), "Italy": ("Italian", 17.0, 27.2), "Spain": ("Spanish", -13.0, 24.7), "Ethiopia": ("Ethiopia", 39.6, 8.4),
                   "Liberia": ("Liberia", -11.0, 3.4, "sea")},
        "again": {"Britain": [("British", 23.8, -29.6), ("Brit.", 7.9, 9.4)], "France": [("Fr.", 46.4, -20.2)], "Portugal": [("Port.", 36.6, -14.9)],
                  "Germany": [("Ger.", 17.0, -22.8), ("Ger.", 12.9, 5.7)]},
    },
    "khanates_1300": {
        "title": "The Mongol khanates, about 1300", "year": 1300, "frame": (22.0, 142.0, 10.0, 72.0), "tol": 1.2, "least": 14.0,
        "proj": (22, 58, 40, 82), "rest": "Other lands", "crop": (0.13, 0.155, 0.05, 0.125),
        "units": {
            "Yuan dynasty": [R("Yuan Dynasty")],
            "Golden Horde": [R("Golden Horde")],
            "Ilkhanate": [R("Ilkhanate")],
            "Chagatai Khanate": [R("Chagatai Khanate")],
        },
        "spots": {"Yuan dynasty": (112.0, 40.0), "Golden Horde": (60.0, 50.5), "Ilkhanate": (55.0, 34.0), "Chagatai Khanate": (76.0, 43.0)},
        "labels": {"Yuan dynasty": ("Yuan dynasty", 105.0, 40.5), "Golden Horde": ("Golden Horde", 61.0, 51.5), "Ilkhanate": ("Ilkhanate", 55.0, 34.0),
                   "Chagatai Khanate": ("Chagatai\nKhanate", 76.5, 42.0)},
    },
}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))["features"]


def records(features, names, year):
    found = {}
    for f in features:
        p = f["properties"]
        if p["Name"] in names and p["FromYear"] <= year <= p["ToYear"] and p["Type"] == "POLITY":
            found.setdefault(p["Name"], []).append(shapely.make_valid(shape(f["geometry"])))
    if missing := set(names) - set(found):
        raise SystemExit(f"{year}: no record of {sorted(missing)}")
    return unary_union([g for gs in found.values() for g in gs])


def polygons(g):
    return [p for p in (g.geoms if hasattr(g, "geoms") else [g]) for p in (polygons(p) if hasattr(p, "geoms") else [p]) if p.geom_type == "Polygon" and not p.is_empty]


def only_polygons(g):
    return MultiPolygon(polygons(g))


def share_out(units, land, reach=1.0, step=0.1):
    """Give each state its part of the land: first what the source says (an earlier state in the list wins where two
    overlap), then the uncovered strips, a tenth of a degree at a time, to whichever state reaches them first."""
    taken, out = shapely.Polygon(), {}
    for name, g in units.items():
        out[name] = only_polygons(g.intersection(land).difference(taken))
        taken = unary_union([taken, out[name]])
    left = only_polygons(land.difference(taken))
    near = {name: units[name] for name in units}                    # grow from the source's outline, also over water
    for _ in range(round(reach / step)):
        if left.is_empty:
            break
        for name in units:
            near[name] = near[name].buffer(step, quad_segs=2)
            gain = only_polygons(left.intersection(near[name]))
            if not gain.is_empty:
                out[name] = unary_union([out[name], gain])
                left = only_polygons(left.difference(gain))
    return out, left


def rounded(points):
    pts = [(round(x, 1), round(y, 1)) for x, y in points]
    return [p for i, p in enumerate(pts) if p != pts[i - 1]]


def make(spec, clio, land_features):
    w, e, s, n = spec["frame"]
    pad = 3.0 if "proj" in spec else 0.0
    frame = box(w - pad, s - pad, e + pad, n + pad)
    if "within" in spec:
        frame = frame.intersection(shapely.Polygon(spec["within"]))
    for b in spec.get("without", ()):
        frame = frame.difference(box(*b))
    land = unary_union([shapely.make_valid(shape(f["geometry"])).intersection(frame) for f in land_features])
    units = {}
    for name, recs in spec["units"].items():
        parts = []
        for r in recs:
            g = records(clio, r.names, r.year or spec["year"])
            if r.only:
                g = g.intersection(box(*r.only))
            for b in r.but:
                g = g.difference(box(*b))
            parts.append(g)
        units[name] = unary_union(parts)
    parts, left = share_out(units, land, spec.get("reach", 1.0))
    for loser, gainer, corners in spec.get("give", ()):
        piece = only_polygons(parts[loser].intersection(shapely.Polygon(corners)))
        parts[loser], parts[gainer] = only_polygons(parts[loser].difference(piece)), unary_union([parts[gainer], piece])
    proj = albers(*spec["proj"]) if "proj" in spec else plate(w, e, s, n)
    if spec.get("rest"):                                              # land of states the map does not name, in one outline or more
        parts[spec["rest"]] = left
        left = MultiPolygon()
    names = [k for k, g in parts.items() if not g.is_empty]
    dense = lambda g: g.segmentize(1.0) if "proj" in spec else g      # a long edge is a curve on a conic map
    flat = [shapely.transform(dense(parts[k]), lambda pts: [proj(a, b) for a, b in pts]) for k in names]
    if "proj" in spec:
        corners = [proj(*p) for p in box(w, s, e, n).segmentize(2.0).exterior.coords]
    else:
        corners = [proj(w, s), proj(e, n)]
    x0, x1 = min(p[0] for p in corners), max(p[0] for p in corners)
    y0, y1 = min(p[1] for p in corners), max(p[1] for p in corners)
    if "crop" in spec:                                                # canvas shares to cut off a conic frame: left, top, right, bottom
        l, t, r, b = spec["crop"]
        x0, x1, y0, y1 = x0 + l * (x1 - x0), x1 - r * (x1 - x0), y0 + t * (y1 - y0), y1 - b * (y1 - y0)
    k = W / (x1 - x0)
    height = round((y1 - y0) * k, 1)
    canvas = box(0, 0, W, height)
    on = lambda g: affine_transform(g, [k, 0, 0, k, -x0 * k, -y0 * k])
    flat = [only_polygons(on(g).buffer(0).intersection(canvas)) for g in flat]
    flat = list(shapely.coverage_simplify(shapely.set_precision(flat, 0.001), spec["tol"], simplify_boundary=True))
    out, dropped = {}, 0
    for name, g in zip(names, flat):
        keep = sorted(polygons(g), key=lambda p: -p.area)
        rings = []
        for i, p in enumerate(keep):
            pts = rounded(list(p.exterior.coords)[:-1])
            if len(pts) >= 3 and p.area >= (spec["least"] if i else 1.0):
                rings.append([list(q) for q in pts])
            else:
                dropped += 1
        if rings:
            out[name] = rings
    place = lambda lon, lat: [round((proj(lon, lat)[0] - x0) * k, 1), round((proj(lon, lat)[1] - y0) * k, 1)]
    # enough to put any place on the canvas again: tools/tests/test_history_maps.py checks cities with it
    view = {"albers": list(spec["proj"])} if "proj" in spec else {"plate": round(math.cos(math.radians((s + n) / 2)), 6)}
    view.update(x0=round(x0, 5), y0=round(y0, 5), k=round(k, 6))
    return {"title": spec["title"], "year": spec["year"], "width": W, "height": height, "view": view, "units": out,
            "spots": {name: place(*p) for name, p in spec["spots"].items()},
            "labels": {name: [words, *place(lon, lat), *beside] for name, (words, lon, lat, *beside) in spec["labels"].items()},
            "again": {name: [[words, *place(lon, lat)] for words, lon, lat in more] for name, more in spec.get("again", {}).items()}}, left, dropped


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cliopatria")
    ap.add_argument("land")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    clio, land = load(args.cliopatria), load(args.land)
    maps = json.loads(args.out.read_text(encoding="utf-8"))["maps"] if args.out.exists() else {}
    for key, spec in MAPS.items():
        if args.only and key not in args.only:
            continue
        maps[key], left, dropped = make(spec, clio, land)
        m = maps[key]
        points = sum(len(r) for u in m["units"].values() for r in u)
        print(f"{key}: {len(m['units'])} states, {sum(map(len, m['units'].values()))} outlines, {points} points, height {m['height']}, "
              f"{len(json.dumps(m, separators=(',', ':'))) / 1024:.0f} KB; {dropped} small outlines left out; land given to no state: "
              + ("; ".join(f"{p.centroid.x:.0f},{p.centroid.y:.0f} ({p.area:.1f})" for p in sorted(polygons(left), key=lambda p: -p.area)[:12] if p.area > 0.05) or "none"))
    args.out.write_text(json.dumps({"source": SOURCE, "maps": {k: maps[k] for k in MAPS if k in maps}}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("wrote", args.out, args.out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
