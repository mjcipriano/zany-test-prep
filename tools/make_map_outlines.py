#!/usr/bin/env python3
"""Outlines of real countries for the maps of real places (content_gen/map_figures.py).

    python3 tools/make_map_outlines.py /path/to/ne_110m_admin_0_countries.geojson

Reads Natural Earth's 1:110m "Admin 0 - Countries" (public domain,
naturalearthdata.com; the GeoJSON copy is in the repository
github.com/nvkelso/natural-earth-vector, file
geojson/ne_110m_admin_0_countries.geojson) and writes
tools/content_gen/data/map_outlines.json: for each region below, every country
that shows in the region's frame, clipped to the frame, projected onto a canvas
300 units wide (equirectangular, east-west distances scaled by the cosine of
the frame's middle latitude), simplified, and with islands too small to see
left out.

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
JOIN = {"N. Cyprus": "Cyprus", "Somaliland": "Somalia"}
RENAME = {"Bosnia and Herz.": "Bosnia and Herzegovina", "Macedonia": "North Macedonia", "Dem. Rep. Congo": "DR Congo",
          "Central African Rep.": "Central African Republic", "S. Sudan": "South Sudan", "Eq. Guinea": "Equatorial Guinea",
          "W. Sahara": "Western Sahara", "eSwatini": "Eswatini", "Czech Rep.": "Czechia", "Congo": "Republic of the Congo",
          "Turkey": "Türkiye"}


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


def main(path):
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
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"source": "Natural Earth 1:110m Admin 0 - Countries (public domain), naturalearthdata.com",
                               "regions": out}, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
