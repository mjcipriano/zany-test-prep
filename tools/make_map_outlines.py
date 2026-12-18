#!/usr/bin/env python3
"""Outlines of real countries for the maps of real places (content_gen/map_figures.py).

    python3 tools/make_map_outlines.py ne_110m_admin_0_countries.geojson ne_110m_admin_1_states_provinces.geojson

(needs the `shapely` package, for the two regions that join outlines; the
generators and the app do not.)

Reads Natural Earth's 1:110m "Admin 0 - Countries" (public domain,
naturalearthdata.com; the GeoJSON copy is in the repository
github.com/nvkelso/natural-earth-vector, file
geojson/ne_110m_admin_0_countries.geojson) and writes
tools/content_gen/data/map_outlines.json: for each region below, every country
that shows in the region's frame, clipped to the frame, projected onto a canvas
300 units wide (equirectangular, east-west distances scaled by the cosine of
the frame's middle latitude), simplified, and with islands too small to see
left out.

Two more regions are made differently:

* "arctic": the lands north of 52 degrees, seen from above the North Pole
  (azimuthal equidistant, the Greenwich meridian pointing down). The pieces
  into which the source cuts Russia at the 180th meridian are joined again.
  Greenland is drawn as part of Denmark, the member of the Arctic Council.
* "usa_1861": the lower 48 states from Natural Earth's 1:110m "Admin 1 -
  States, Provinces" (Albers equal-area conic), redrawn as the 34 states of
  early 1861: West Virginia is joined to Virginia, of which it was then part,
  the District of Columbia to Maryland, and the thirteen later states that
  were then territories are joined into one outline, "Territories", with none
  of their later borders. The borders between the states of 1861 are the
  borders those states have today.

The output is committed, so that generating content needs neither the source
file nor the network. Run this again only to change a frame or the detail.

Three things about the source that the questions must allow for:
* at this scale it has no Malta and no Singapore (too small), so a map of the
  European Union shows 26 of its 27 members and a map of ASEAN 10 of its 11;
* it draws Northern Cyprus and Somaliland as separate outlines; here they are
  joined to Cyprus and Somalia, the states that the organizations in the
  questions count them under;
* its borders are those of the present day. They are not right for any map of
  the past.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "content_gen" / "data" / "map_outlines.json"
W = 300.0
# name: (west, east, south, north, simplification in canvas units, smallest island kept in square units)
REGIONS = {
    "europe": (-11.0, 40.5, 34.8, 71.3, 0.8, 6.0),
    "southeast_asia": (91.5, 151.0, -12.5, 29.0, 0.75, 5.0),
    "africa": (-19.0, 53.0, -36.0, 38.5, 1.0, 6.0),
}
JOIN = {"N. Cyprus": "Cyprus", "Somaliland": "Somalia", "Greenland": "Denmark"}
RENAME = {"Bosnia and Herz.": "Bosnia and Herzegovina", "Macedonia": "North Macedonia", "Dem. Rep. Congo": "DR Congo",
          "Central African Rep.": "Central African Republic", "S. Sudan": "South Sudan", "Eq. Guinea": "Equatorial Guinea",
          "W. Sahara": "Western Sahara", "eSwatini": "Eswatini", "Czech Rep.": "Czechia", "Congo": "Republic of the Congo",
          "Turkey": "Türkiye", "United States of America": "United States"}
# where a letter may stand in the two regions made with their own projections: (longitude, latitude)
ARCTIC_ANCHORS = {"Canada": (-105.0, 62.0), "Denmark": (-42.0, 72.0), "Russia": (95.0, 66.0), "United States": (-152.0, 65.0),
                  "Norway": (9.0, 61.2), "Sweden": (15.5, 62.0), "Finland": (26.0, 63.5), "Iceland": (-18.5, 64.9),
                  "United Kingdom": (-2.0, 54.0), "Kazakhstan": (68.0, 53.5), "Belarus": (28.0, 53.6)}
LATER_STATES = ["Nevada", "Colorado", "Nebraska", "North Dakota", "South Dakota", "Montana", "Washington", "Idaho", "Wyoming", "Utah",
                "Oklahoma", "New Mexico", "Arizona"]
USA_ANCHORS = {"South Carolina": (-80.9, 33.9), "Mississippi": (-89.7, 32.7), "Alabama": (-86.8, 32.8), "Georgia": (-83.4, 32.7),
               "Texas": (-99.0, 31.5), "Louisiana": (-92.4, 31.0), "Florida": (-81.6, 28.5), "Virginia": (-78.6, 37.5),
               "North Carolina": (-79.2, 35.5), "Tennessee": (-86.5, 35.8), "Arkansas": (-92.4, 34.8), "Kentucky": (-85.3, 37.5),
               "Missouri": (-92.5, 38.4), "Ohio": (-82.8, 40.3), "Pennsylvania": (-77.8, 40.9), "New York": (-75.5, 43.0),
               "Illinois": (-89.2, 40.0), "Iowa": (-93.5, 42.0), "California": (-120.0, 37.0), "Kansas": (-98.3, 38.5),
               "Indiana": (-86.3, 40.0), "Michigan": (-84.7, 43.5), "Wisconsin": (-89.8, 44.6), "Minnesota": (-94.3, 46.0),
               "Oregon": (-120.5, 43.9), "Maine": (-69.2, 45.3), "Territories": (-108.0, 41.0)}


def clip(ring, w, e, s, n):
    """Sutherland-Hodgman: the part of a ring inside the frame."""
    def cut(pts, inside, cross):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if inside(p):
                if not inside(q):
                    out.append(cross(q, p))
                out.append(p)
            elif inside(q):
                out.append(cross(q, p))
        return out
    at_x = lambda x: lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    at_y = lambda y: lambda a, b: (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)
    pts = [tuple(p[:2]) for p in ring]
    for inside, cross in ((lambda p: p[0] >= w, at_x(w)), (lambda p: p[0] <= e, at_x(e)),
                          (lambda p: p[1] >= s, at_y(s)), (lambda p: p[1] <= n, at_y(n))):
        pts = cut(pts, inside, cross)
        if len(pts) < 3:
            return []
    return pts


def simplify(pts, tol):
    """Douglas-Peucker on a closed ring (split at its two farthest-apart points)."""
    def dp(seg):
        if len(seg) < 3:
            return seg
        (x0, y0), (x1, y1) = seg[0], seg[-1]
        d = math.hypot(x1 - x0, y1 - y0) or 1e-9
        k, far = max(((i, abs((x1 - x0) * (y0 - p[1]) - (x0 - p[0]) * (y1 - y0)) / d) for i, p in enumerate(seg[1:-1], 1)),
                     key=lambda t: t[1])
        return seg if False else (dp(seg[:k + 1])[:-1] + dp(seg[k:]) if far > tol else [seg[0], seg[-1]])
    if len(pts) < 5:
        return pts
    j = max(range(len(pts)), key=lambda i: math.hypot(pts[i][0] - pts[0][0], pts[i][1] - pts[0][1]))
    return dp(pts[:j + 1])[:-1] + dp(pts[j:] + [pts[0]])[:-1]


def area(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2


def rings(geom):
    polys = [geom] if geom.geom_type == "Polygon" else list(getattr(geom, "geoms", []))
    return [list(p.exterior.coords)[:-1] for p in polys if p.geom_type == "Polygon" and not p.is_empty]


def finish(by_name, tol, least):
    """Simplify, round and sort each name's outlines as the other regions' are."""
    out = {}
    for name, geom in by_name.items():
        polys = []
        for ring in rings(geom):
            pts = [[round(x, 1), round(y, 1)] for x, y in simplify(ring, tol)]
            pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
            if len(pts) >= 3 and area(pts) > 0.4:
                polys.append(pts)
        polys.sort(key=area, reverse=True)
        if polys:
            out[name] = [p for i, p in enumerate(polys) if i == 0 or area(p) >= least]
    return dict(sorted(out.items()))


def arctic(features, south=52.0, tol=0.8, least=6.0):
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    scale = (W / 2 - 2) / (90 - south)
    c = W / 2

    def to_canvas(lon, lat):
        r = (90 - lat) * scale
        return (c + r * math.sin(math.radians(lon)), c + r * math.cos(math.radians(lon)))

    def dense(ring):                                              # a long edge is a curve on this map: give it points
        out = []
        for a, b in zip(ring, ring[1:] + ring[:1]):
            n = max(1, int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) // 1.5))
            out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        return out
    disc = Point(c, c).buffer((90 - south) * scale, 96)
    by_name = {}
    for f in features:
        name = f["properties"]["NAME"]
        name = RENAME.get(JOIN.get(name, name), JOIN.get(name, name))
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            ring = [tuple(p[:2]) for p in poly[0]]
            if max(lat for _, lat in ring) < south:
                continue
            ring = [(lon, max(lat, 30.0)) for lon, lat in ring]       # far south of the frame: keep the projection tame
            shape = Polygon([to_canvas(*p) for p in dense(ring)]).buffer(0)
            by_name.setdefault(name, []).append(shape)
    by_name = {name: unary_union([s.buffer(0.05) for s in shapes]).buffer(-0.05).intersection(disc) for name, shapes in by_name.items()}
    anchors = {name: [round(v, 1) for v in to_canvas(*p)] for name, p in ARCTIC_ANCHORS.items()}
    return {"width": W, "height": W, "pole": [c, c], "south": south, "countries": finish(by_name, tol, least), "anchors": anchors}


def usa_1861(path, tol=0.7, least=6.0):
    from shapely.geometry import shape as as_shape
    from shapely.affinity import affine_transform
    from shapely.ops import transform, unary_union
    p1, p2, p0, l0 = (math.radians(v) for v in (29.5, 45.5, 37.5, -96.0))
    n = (math.sin(p1) + math.sin(p2)) / 2
    C = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho = lambda lat: math.sqrt(C - 2 * n * math.sin(lat)) / n

    def albers(lon, lat, z=None):
        theta = n * (math.radians(lon) - l0)
        r = rho(math.radians(lat))
        return (r * math.sin(theta), -(rho(p0) - r * math.cos(theta)))
    states = {}
    for f in json.loads(Path(path).read_text(encoding="utf-8"))["features"]:
        name = f["properties"]["name"]
        if name not in ("Alaska", "Hawaii"):
            states[name] = transform(albers, as_shape(f["geometry"])).buffer(0)
    join = lambda names: unary_union([states.pop(k).buffer(0.0004) for k in names]).buffer(-0.0004)
    states["Virginia"] = join(["Virginia", "West Virginia"])
    states["Maryland"] = join(["Maryland", "District of Columbia"])
    states["Territories"] = join(LATER_STATES)
    x0, y0, x1, y1 = unary_union(list(states.values())).bounds
    k = (W - 8) / (x1 - x0)
    place = lambda x, y: ((x - x0) * k + 4, (y - y0) * k + 4)
    by_name = {name: affine_transform(g, [k, 0, 0, k, 4 - x0 * k, 4 - y0 * k]) for name, g in states.items()}
    anchors = {name: [round(v, 1) for v in place(*albers(*p))] for name, p in USA_ANCHORS.items()}
    return {"width": W, "height": round((y1 - y0) * k + 8, 1), "countries": finish(by_name, tol, least), "anchors": anchors}


def main(path, states_path=None):
    features = json.loads(Path(path).read_text(encoding="utf-8"))["features"]
    out = {}
    for region, (w, e, s, n, tol, least) in REGIONS.items():
        k = math.cos(math.radians((s + n) / 2))
        scale = W / ((e - w) * k)
        height = round((n - s) * scale, 1)
        to_canvas = lambda p: ((p[0] - w) * k * scale, (n - p[1]) * scale)
        countries = {}
        for f in features:
            name = f["properties"]["NAME"]
            name = JOIN.get(name, name)
            name = RENAME.get(name, name)
            g = f["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                ring = clip(poly[0], w, e, s, n)                      # outer ring only: no country here has a hole that shows
                if not ring:
                    continue
                pts = simplify([to_canvas(p) for p in ring], tol)
                pts = [[round(x, 1), round(y, 1)] for x, y in pts]
                pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
                if len(pts) >= 3 and area(pts) > 0.4:
                    countries.setdefault(name, []).append(pts)
        for name, polys in list(countries.items()):
            polys.sort(key=area, reverse=True)
            countries[name] = [p for i, p in enumerate(polys) if i == 0 or area(p) >= least]
        out[region] = {"west": w, "east": e, "south": s, "north": n, "k": round(k, 6), "scale": round(scale, 6),
                       "width": W, "height": height, "countries": dict(sorted(countries.items()))}
        print(region, "height", height, "countries", len(countries), "outlines", sum(len(v) for v in countries.values()),
              "points", sum(len(p) for v in countries.values() for p in v))
    out["arctic"] = arctic(features)
    if states_path:
        out["usa_1861"] = usa_1861(states_path)
    else:                                                             # keep the committed one when the second file is not given
        out["usa_1861"] = json.loads(OUT.read_text(encoding="utf-8"))["regions"]["usa_1861"]
    for region in ("arctic", "usa_1861"):
        v = out[region]["countries"]
        print(region, "height", out[region]["height"], "names", len(v), "outlines", sum(len(o) for o in v.values()),
              "points", sum(len(p) for o in v.values() for p in o))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": "Natural Earth 1:110m Admin 0 - Countries and Admin 1 - States, Provinces (public domain), naturalearthdata.com",
                               "regions": out}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main(*sys.argv[1:3])
