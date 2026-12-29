"""Figures: graphs and diagrams for questions.

A question shows a figure through ``stim=stimulus(fig)``, where ``fig`` is a
dict drawn by the app (``lib/features/lessons/figure_view.dart``). This module
builds those dicts and checks them. There are two kinds:

``graph``
    Numbered axes carrying straight lines, smooth curves, points (filled or
    open), shaded regions, a histogram, a bar chart, a dot plot or box plots.
    Build one with :func:`graph` (general), or :func:`curve`,
    :func:`piecewise`, :func:`line_graph`, :func:`scatter_plot`,
    :func:`histogram`, :func:`bar_chart`, :func:`dot_plot`, :func:`boxplot`.

``diagram``
    Shapes, arrows, labels and standard symbols on a canvas 300 units wide
    (one unit is about one pixel on a phone). Build one from elements with
    :func:`diagram`, or use a builder that lays the whole thing out:
    :func:`free_body`, :func:`circuit`, :func:`food_web`, :func:`cycle`,
    :func:`layers`, :func:`tree`, :func:`pedigree`, :func:`venn`,
    :func:`network`, :func:`flowchart`, :func:`rings`, :func:`sectors`,
    :func:`particles`.

Every builder returns a complete figure with an ``alt`` description written
from the same data, so that someone who cannot see the figure can still answer
the question. The description starts with the data, not with a phrase common
to every figure of its type: the content checks tell two figures apart by the
start of that text.

:func:`validate` returns what is wrong with a figure (an empty list when it is
sound). ``tools/validate_content.py`` runs it on every figure in the bank.
``docs/content.md`` has the schema; ``docs/question-rules.md`` has the rules
for using figures in questions.
"""
from __future__ import annotations

import math
import random

W = 300                     # logical width of a diagram laid out here
PALETTE = ("ink", "accent", "amber", "teal", "rose", "muted", "surface")
HUES = ("accent", "teal", "amber", "rose")
LEGACY_KINDS = ("right_triangle", "rect", "circle", "box", "cylinder", "scatter")
KINDS = LEGACY_KINDS + ("graph", "diagram")
MINUS = "−"


def stimulus(fig):
    """Wrap a figure as a question's stimulus."""
    return {"type": "figure", "figure": fig}


# --------------------------------------------------------------------------- numbers and text

def _g(v):
    """A number as a reader would write it: no trailing zeros, a true minus sign."""
    if isinstance(v, str):
        return v
    v = round(float(v), 6)
    return f"{v:g}".replace("-", MINUS)


def _xy(p):
    return f"({_g(p[0])}, {_g(p[1])})"


def _num(v, places):
    v = round(float(v), places)
    return int(v) if v == int(v) else v


def _places(lo, hi):
    """Decimal places that keep a coordinate within a two-thousandth of the range."""
    span = abs(hi - lo) or 1
    return max(0, 3 - int(math.floor(math.log10(span))))


def _join(items, last="and"):
    items = [str(i) for i in items]
    if len(items) <= 1:
        return "".join(items)
    if len(items) == 2:
        return f"{items[0]} {last} {items[1]}"
    return ", ".join(items[:-1]) + f" {last} {items[-1]}"


_NARROW, _MID, _WIDE = set(" "), set("iljI.,:;'|!"), set("mwMW")
_THIN = set("ftr()[]-–/")


def text_width(text, size=12, bold=True):
    """About how many pixels wide the app draws a line of text. It errs on
    the wide side, so a box sized with it holds its label."""
    total = 0.0
    for ch in text:
        if ch in _NARROW:
            total += 0.26
        elif ch in _MID:
            total += 0.29
        elif ch in _THIN:
            total += 0.37
        elif ch in _WIDE:
            total += 0.88
        elif ch.isupper():
            total += 0.67
        elif ch.isdigit():
            total += 0.58
        else:
            total += 0.57
    return total * size


def wrap(text, max_width, size=12, bold=True):
    """Break text into lines no wider than ``max_width``. Returns the lines."""
    lines = []
    for part in str(text).split("\n"):
        line = ""
        for word in part.split():
            trial = f"{line} {word}".strip()
            if line and text_width(trial, size, bold) > max_width:
                lines.append(line)
                line = word
            else:
                line = trial
        lines.append(line)
    return lines


def _block(text, max_width, size=12, bold=True):
    """Wrapped text and the size of the block: (text, width, height)."""
    lines = wrap(text, max_width, size, bold)
    return "\n".join(lines), max(text_width(l, size, bold) for l in lines), len(lines) * size * 1.15


def _tidy(d):
    """Drop keys whose value is None, False, "" or an empty list."""
    return {k: v for k, v in d.items()
            if not (v is None or v is False or (isinstance(v, (str, list, tuple)) and len(v) == 0))}


# =========================================================================== graphs

def axis(lo, hi, step=None, *, ticks=None):
    """An axis from ``lo`` to ``hi`` with a tick every ``step``, or at
    ``ticks``: numbers, or ``(value, "label")`` pairs for text such as "π/2"."""
    if ticks is None:
        if step is None:
            raise ValueError("an axis needs a step or a list of ticks")
        n = int(round((hi - lo) / step))
        ticks = [_num(lo + i * step, 6) for i in range(n + 1)]
    out = []
    for t in ticks:
        if isinstance(t, (tuple, list)):
            out.append({"value": t[0], "label": str(t[1])})
        else:
            out.append(t)
    return {"lo": lo, "hi": hi, "ticks": out}


def _axis(spec):
    if isinstance(spec, dict):
        return spec
    return axis(*spec)


def line(label, points, *, dashed=False, style=None, curve=False, arrows=None, markers=None, label_at=None, color=None):
    """One line of a graph through ``points``.

    ``curve=True`` smooths it (a curve through the points that never swings
    past them); ``style`` is "dashed", "dotted", "dashdot" or "long";
    ``arrows`` is "start", "end" or "both"; ``markers`` is True or a shape
    ("circle", "square", "triangle", "diamond"); ``label_at`` is "start",
    "end" (the default), "none" or an ``(x, y)`` place for the name."""
    return _tidy({"label": label, "points": [list(p) for p in points], "dashed": dashed, "style": style, "curve": curve,
                  "arrows": arrows, "markers": markers,
                  "label_at": list(label_at) if isinstance(label_at, tuple) else label_at, "color": color})


def fn(label, f, x0, x1, *, n=32, **style):
    """A line that follows ``f(x)`` from ``x0`` to ``x1``. Where the function
    leaves the axes or is undefined (``f`` returns None or raises), the line
    is cut there and resumes when it comes back, so 1/x or tan x can be
    drawn. Takes the same styling as :func:`line`.

    The function is sampled at ``n + 1`` points, with one moved onto each
    peak and trough, and the app draws a smooth curve through the samples.
    Raise ``n`` for a function that wiggles a lot; lower it to keep a large
    question bank small."""
    return {"label": label, "_fn": f, "_x": (x0, x1), "_n": n, **_tidy(style)}


def point(x, y, label="", *, open=False, label_pos=None, color=None):
    """A marked point: a filled dot, or an open circle with ``open=True``.
    ``label_pos`` ("n", "ne", "e", "se", "s", "sw", "w", "nw") fixes where its
    name goes; left out, the app finds a free place."""
    return _tidy({"x": x, "y": y, "label": label, "open": open, "label_pos": label_pos, "color": color})


def under(line_label, x0, x1, *, label="", base=None, color=None, hatch=False, label_at=None):
    """Shade the area under a line, from ``x0`` to ``x1``, down to ``base``
    (zero unless given)."""
    return _tidy({"kind": "under", "line": line_label, "from": x0, "to": x1, "base": base, "label": label, "color": color,
                  "hatch": hatch, "label_at": list(label_at) if label_at else None})


def between(line_a, line_b, x0, x1, *, label="", color=None, hatch=False, label_at=None):
    """Shade the area between two lines, from ``x0`` to ``x1``."""
    return _tidy({"kind": "between", "lines": [line_a, line_b], "from": x0, "to": x1, "label": label, "color": color,
                  "hatch": hatch, "label_at": list(label_at) if label_at else None})


def area(points, *, label="", color=None, hatch=False, label_at=None):
    """Shade a polygon given by its corners."""
    return _tidy({"kind": "polygon", "points": [list(p) for p in points], "label": label, "color": color, "hatch": hatch,
                  "label_at": list(label_at) if label_at else None})


def _sample(f, x0, x1, n, y_lo, y_hi, px, py):
    """Sample f on [x0, x1] and cut the result where it leaves [y_lo, y_hi]."""
    def at(x):
        try:
            y = f(x)
        except (ZeroDivisionError, ValueError, OverflowError):
            return None
        if y is None or isinstance(y, complex) or math.isnan(y) or math.isinf(y):
            return None
        return y

    def inside(y):
        return y is not None and y_lo - 1e-9 <= y <= y_hi + 1e-9

    def edge(xa, xb):
        """Between a sample inside the range (xa) and one outside (xb), the
        last x at which the curve is still inside."""
        for _ in range(30):
            mid = (xa + xb) / 2
            if inside(at(mid)):
                xa = mid
            else:
                xb = mid
        y = at(xa)
        return xa, min(max(y, y_lo), y_hi)

    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    # Move a sample onto each turning point, so that the peak or trough the
    # reader sees (and the description names) is the true one.
    ys = [at(x) for x in xs]
    exact = {}
    for i in range(1, n):
        ya, yb, yc = ys[i - 1], ys[i], ys[i + 1]
        if None in (ya, yb, yc) or not ((yb >= ya and yb >= yc) or (yb <= ya and yb <= yc)) or ya == yb == yc:
            continue
        sign = 1 if yb >= ya else -1
        lo, hi = xs[i - 1], xs[i + 1]
        for _ in range(60):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            y1, y2 = at(m1), at(m2)
            if y1 is None or y2 is None:
                break
            if sign * y1 < sign * y2:
                lo = m1
            else:
                hi = m2
        else:
            best = (lo + hi) / 2
            if xs[i - 1] < best < xs[i + 1] and at(best) is not None:
                xs[i], ys[i] = best, at(best)         # so that a sample at the same height next to it is no second turn
                exact[_num(best, px)] = "high" if sign > 0 else "low"
    segments, cur = [], []
    prev_x, prev_in = None, False
    for x in xs:
        y = at(x)
        ok = inside(y)
        if ok and not prev_in and prev_x is not None:
            cur.append(edge(x, prev_x))
        if ok:
            cur.append((x, y))
        elif prev_in:
            cur.append(edge(prev_x, x))
            segments.append(cur)
            cur = []
        prev_x, prev_in = x, ok
    if cur:
        segments.append(cur)
    out = []
    for seg in segments:
        pts = []
        for x, y in seg:
            p = [_num(x, px), _num(y, py)]
            if not pts or p != pts[-1]:
                pts.append(p)
        if len(pts) >= 2:
            out.append(pts)
    turns = [[(i, exact[p[0]]) for i, p in enumerate(pts) if 0 < i < len(pts) - 1 and p[0] in exact] for pts in out]
    return out, turns


def _segments(ln):
    return ln["segments"] if "segments" in ln else [ln["points"]]


def _turns(pts):
    """The interior points where a path stops rising or falling, as
    (index, "low" | "high")."""
    out, last, flat_from = [], 0, None
    for i in range(1, len(pts)):
        d = pts[i][1] - pts[i - 1][1]
        sign = (d > 1e-9) - (d < -1e-9)
        if not sign:
            if flat_from is None:
                flat_from = i - 1
            continue
        if last and sign != last:
            # the middle of a level stretch, when the turn has one
            at = (flat_from + i - 1) // 2 if flat_from is not None else i - 1
            out.append((at, "low" if last < 0 else "high"))
        last, flat_from = sign, None
    return out


def _path_parts(seg, curve, turns=None):
    """Where one unbroken piece of a line goes, as a list of phrases; the
    first names its starting point. ``turns`` are its turning points as
    (index, "low" | "high") when they are known exactly."""
    a, b = seg[0], seg[-1]
    if len(seg) == 2:
        return [f"from {_xy(a)}", f"to {_xy(b)}"]
    if not curve and len(seg) <= 8:
        return [f"from {_xy(a)}", "through " + ", ".join(_xy(p) for p in seg[1:-1]), f"to {_xy(b)}"]
    parts = [f"from {_xy(a)}"]
    turns = _turns(seg) if turns is None else turns
    for i, kind in turns[:4]:
        parts.append(f"{'down' if kind == 'low' else 'up'} to a {kind} point at {_xy(seg[i])}")
    if turns:
        parts.append(f"then {'up' if b[1] > seg[turns[-1][0]][1] else 'down'} to {_xy(b)}")
    else:
        way = "level" if b[1] == a[1] else ("up" if b[1] > a[1] else "down")
        parts.append(f"{way} to {_xy(b)}")
        inner = [seg[len(seg) * q // 4] for q in (1, 2, 3)] if len(seg) > 5 else seg[1:-1]
        parts.append("passing through " + ", ".join(_xy(p) for p in inner))
    return parts


def _path_words(seg, curve, turns=None):
    parts = _path_parts(seg, curve, turns)
    return " ".join(parts) if len(parts) == 2 or parts[1].startswith("through") else ", ".join(parts)


def _describe_line(ln, turns=None):
    """A sentence that says where a line runs."""
    segs = _segments(ln)
    curved = bool(ln.get("curve")) or any(len(s) > 8 for s in segs)
    label = ln.get("label") or ("The curve" if curved else "The line")
    said = [_path_words(seg, curved, turns[i] if turns else None) for i, seg in enumerate(segs)]
    if len(said) > 1:
        return f"{label} is drawn in {len(said)} pieces: " + "; ".join(said) + "."
    return f"{label} {'curves' if curved and ln.get('label') else 'runs'} {said[0]}."


def _axis_words(name, label, ax):
    """An axis in words. Ticks with their own text ("π/2") are listed, and
    the ends of the axis are given in that text where a tick sits on them."""
    named = {}
    for t in ax["ticks"]:
        if isinstance(t, dict):
            named[round(float(t["value"]), 6)] = str(t["label"])

    def end(v):
        return named.get(round(float(v), 6)) or _g(round(float(v), 3))
    marks = [str(t["label"]) if isinstance(t, dict) else _g(t) for t in ax["ticks"]]
    extra = f", marked at {_join(marks)}" if named else ""
    return f"{name} axis: {label or 'no title'}, {end(ax['lo'])} to {end(ax['hi'])}{extra}."


def graph(caption, x_label, y_label, x, y, *, lines=(), points=(), regions=(), hlines=(), vlines=(), guides=(), notes=(),
          histogram=None, legend=False, grid=True, alt=None, alt_first=""):
    """A graph on numbered axes.

    ``x`` and ``y`` are ``(lo, hi, step)`` or :func:`axis`. ``lines`` are made
    with :func:`line` and :func:`fn`; ``points`` with :func:`point`;
    ``regions`` with :func:`under`, :func:`between` and :func:`area`.
    ``hlines`` and ``vlines`` are ``{"y": 8, "label": "Ceiling"}`` and
    ``{"x": 60, "label": "LRAS"}`` (dashed reference lines); ``guides`` are
    ``{"x": 40, "y": 10}`` (dashed drops from a point to both axes);
    ``notes`` are ``{"x": 3, "y": 4, "text": "Shortage"}``.

    ``legend=True`` names the lines in a legend under the graph, each with
    its own dash pattern, instead of at their ends. Use it when the ends are
    crowded. The description is written from the data; ``alt_first`` adds a
    sentence before it and ``alt`` replaces it.
    """
    xa, ya = _axis(x), _axis(y)
    px, py = _places(xa["lo"], xa["hi"]), _places(ya["lo"], ya["hi"])
    drawn, turns = [], {}
    for ln in lines:
        ln = dict(ln)
        if "_fn" in ln:
            f, (x0, x1), n = ln.pop("_fn"), ln.pop("_x"), ln.pop("_n")
            segs, turns[len(drawn)] = _sample(f, max(x0, xa["lo"]), min(x1, xa["hi"]), n, ya["lo"], ya["hi"], px, py)
            if not segs:
                raise ValueError(f"line {ln.get('label')!r} never enters the axes")
            label = ln.pop("label")
            ln = {"label": label, **({"points": segs[0]} if len(segs) == 1 else {"segments": segs}), "curve": True, **ln}
        drawn.append(ln)
    fig = {"kind": "graph"}
    if caption:
        fig["caption"] = caption
    fig.update({"x_label": x_label, "y_label": y_label, "x_min": xa["lo"], "x_max": xa["hi"], "y_min": ya["lo"],
                "y_max": ya["hi"], "x_ticks": xa["ticks"], "y_ticks": ya["ticks"]})
    if drawn:
        fig["lines"] = drawn
    for key, value in (("points", points), ("regions", regions), ("hlines", hlines), ("vlines", vlines),
                       ("guides", guides), ("notes", notes)):
        if value:
            fig[key] = [dict(v) for v in value]
    if histogram:
        fig["histogram"] = histogram
    if legend:
        fig["legend"] = True
    if not grid:
        fig["grid"] = False
    fig["alt"] = alt or _graph_alt(fig, xa, ya, alt_first, turns)
    return _checked(fig)


def _checked(fig):
    """The figure, once it passes :func:`validate` (a builder never hands
    back a figure the content checks would reject)."""
    errors = validate(fig)
    if errors:
        raise ValueError("figure is not valid: " + "; ".join(errors))
    return fig


def _graph_alt(fig, xa, ya, first="", turns=None):
    said = [first] if first else []
    for i, ln in enumerate(fig.get("lines", ())):
        said.append(_describe_line(ln, (turns or {}).get(i)))
        style = "dashed" if ln.get("dashed") else ln.get("style")
        if style and ln.get("label"):
            said.append(f"{ln['label']} is {style}.")
    for h in fig.get("hlines", ()):
        said.append(f"A dashed horizontal line marks {h.get('label') or 'a level'} at {_g(h['y'])}.")
    for v in fig.get("vlines", ()):
        said.append(f"A dashed vertical line marks {v.get('label') or 'a value'} at {_g(v['x'])}.")
    for p in fig.get("points", ()):
        kind = "An open circle" if p.get("open") else ("Point" if p.get("label") else "A filled dot")
        name = f" {p['label']}" if p.get("label") else ""
        said.append(f"{kind}{name} is at ({_g(p['x'])}, {_g(p['y'])}).")
    for r in fig.get("regions", ()):
        name = f", labeled {r['label']}" if r.get("label") else ""
        span = f"from {_g(r.get('from', xa['lo']))} to {_g(r.get('to', xa['hi']))} on the horizontal axis"
        if r["kind"] == "under":
            said.append(f"The area under {r['line']} {span}, down to {_g(r.get('base', max(ya['lo'], 0)))}, is shaded{name}.")
        elif r["kind"] == "between":
            said.append(f"The area between {r['lines'][0]} and {r['lines'][1]} {span} is shaded{name}.")
        else:
            said.append("The area with corners " + ", ".join(_xy(p) for p in r["points"]) + f" is shaded{name}.")
    for n in fig.get("notes", ()):
        said.append(f"The words “{n['text']}” are written near ({_g(n['x'])}, {_g(n['y'])}).")
    h = fig.get("histogram")
    if h:
        bars = [f"{_g(a)} to {_g(b)}: {_g(c)}" for a, b, c in zip(h["edges"], h["edges"][1:], h["counts"])]
        said.append("Histogram bars, by interval: " + "; ".join(bars) + ".")
    said.append(_axis_words("Horizontal", fig.get("x_label"), xa))
    said.append(_axis_words("Vertical", fig.get("y_label"), ya))
    return " ".join(said)


def curve(caption, x_label, y_label, x, y, curves, **kw):
    """Smooth curves on one pair of axes.

    ``curves`` is a list of ``(label, what)`` or ``(label, what, {style})``
    where ``what`` is a function of x or a list of points to pass a smooth
    curve through. Everything :func:`graph` takes (points, regions, legend,
    ...) can be passed as well."""
    xa = _axis(x)
    lines = []
    for item in curves:
        label, what = item[0], item[1]
        style = dict(item[2]) if len(item) > 2 else {}
        if callable(what):
            x0, x1 = style.pop("domain", (xa["lo"], xa["hi"]))
            lines.append(fn(label, what, x0, x1, **style))
        else:
            lines.append(line(label, what, **{"curve": True, **style}))
    return graph(caption, x_label, y_label, xa, y, lines=lines, **kw)


def piecewise(caption, x_label, y_label, x, y, pieces, *, name="f", dots=(), **kw):
    """A function drawn in pieces, with open and closed ends.

    Each piece is ``(what, start, end)``: ``what`` is a list of points or
    ``(function, x0, x1)``; ``start`` and ``end`` say how that end is drawn:
    "closed" (a filled dot: the value belongs to the piece), "open" (an open
    circle: it does not), "arrow" (the piece carries on) or None. ``dots`` are
    extra single points ``(x, y, "closed" | "open")``."""
    xa, ya = _axis(x), _axis(y)
    px, py = _places(xa["lo"], xa["hi"]), _places(ya["lo"], ya["hi"])
    lines, marks, said = [], [], []
    notes = {"open": "open circle, not included", "closed": "filled dot, included", "arrow": "arrow, the graph carries on"}
    for what, start, end in pieces:
        turns = None
        if callable(what[0]):
            f, x0, x1 = what
            segs, found = _sample(f, x0, x1, 24, ya["lo"], ya["hi"], px, py)
            if len(segs) != 1:
                raise ValueError("a piece must stay inside the axes; split it")
            pts, turns = segs[0], found[0]
        else:
            pts = [list(p) for p in what]
        arrows = ("both" if start == "arrow" and end == "arrow" else "start" if start == "arrow"
                  else "end" if end == "arrow" else None)
        curved = callable(what[0]) and len(pts) > 2          # points given by hand are joined by straight lines
        lines.append(_tidy({"label": "", "points": pts, "color": "accent", "arrows": arrows, "curve": curved}))
        ends = []
        for p, how in ((pts[0], start), (pts[-1], end)):
            if how in ("open", "closed"):
                marks.append(point(p[0], p[1], open=how == "open", color="accent"))
            ends.append(_xy(p) + (f" ({notes[how]})" if how in notes else ""))
        words = f"from {ends[0]} to {ends[1]}"
        if curved:
            words += " (a curve going " + ", ".join(_path_parts(pts, True, turns)[1:]) + ")"
        elif len(pts) > 2:
            words += " (straight lines through " + ", ".join(_xy(p) for p in pts[1:-1]) + ")"
        said.append(words)
    for dx, dy, how in dots:
        marks.append(point(dx, dy, open=how == "open", color="accent"))
        said.append(f"a single {'open circle' if how == 'open' else 'filled dot'} at {_xy((dx, dy))}")
    first = f"The graph of {name} has {len(said)} parts: " + "; ".join(said) + "."
    alt = kw.pop("alt", None) or " ".join([first, _axis_words("Horizontal", x_label, xa), _axis_words("Vertical", y_label, ya)])
    return graph(caption, x_label, y_label, xa, ya, lines=lines, points=list(marks) + list(kw.pop("points", ())), alt=alt,
                 **kw)


def line_graph(caption, x_label, y_label, x, y, series, *, legend=None, markers=True, **kw):
    """Data joined by straight lines, with a marker at each value.

    ``series`` is a list of ``(label, points)``. With more than one series a
    legend is drawn unless ``legend=False`` (then each is named at its end)."""
    use_legend = len(series) > 1 if legend is None else legend
    lines = [line(label, pts, markers=markers) for label, pts in series]
    said = [f"{label}: " + ", ".join(_xy(p) for p in pts) + "." for label, pts in series]
    xa, ya = _axis(x), _axis(y)
    alt = " ".join(said + [_axis_words("Horizontal", x_label, xa), _axis_words("Vertical", y_label, ya)])
    return graph(caption, x_label, y_label, xa, ya, lines=lines, legend=use_legend, alt=kw.pop("alt", alt), **kw)


def scatter_plot(caption, x_label, y_label, x, y, pts, *, fit=None, **kw):
    """A scatterplot of ``pts``; ``fit=(label, [(x0, y0), (x1, y1)])`` adds a
    line of best fit."""
    xa, ya = _axis(x), _axis(y)
    alt = f"Scatterplot of {len(pts)} points: " + ", ".join(_xy(p) for p in pts) + "."
    lines = []
    if fit:
        lines.append(line(fit[0], fit[1], color="ink"))
        alt += f" {_describe_line(lines[0])}"
    alt += " " + _axis_words("Horizontal", x_label, xa) + " " + _axis_words("Vertical", y_label, ya)
    return graph(caption, x_label, y_label, xa, ya, lines=lines, points=[point(px_, py_, color="accent") for px_, py_ in pts],
                 alt=kw.pop("alt", alt), **kw)


def _nice_step(top):
    """A tick step that gives four to eight ticks up to ``top``."""
    if top <= 0:
        return 1
    raw = top / 5
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag:
            step = m * mag
            break
    return int(step) if step == int(step) else step


def _count_axis(values, y):
    if y is not None:
        return _axis(y)
    top = max(values)
    step = _nice_step(top)
    hi = step * math.ceil(top / step - 1e-9)
    return axis(0, _num(hi, 6), step)


def histogram(caption, x_label, y_label, edges, counts, *, y=None, **kw):
    """A histogram: ``counts[i]`` is the height of the bar from ``edges[i]``
    to ``edges[i + 1]``. ``y`` is ``(lo, hi, step)``; left out, it is chosen
    from the counts."""
    if len(edges) != len(counts) + 1:
        raise ValueError("a histogram needs one more edge than counts")
    xa, ya = axis(edges[0], edges[-1], ticks=list(edges)), _count_axis(counts, y)
    return graph(caption, x_label, y_label, xa, ya, histogram={"edges": list(edges), "counts": list(counts)}, **kw)


def bar_chart(caption, x_label, y_label, categories, values, *, y=None, show_values=False, alt=None):
    """A bar chart. ``values`` is a list (one bar for each category) or, for
    grouped bars, a list of ``(series label, [values])``; grouped bars get a
    legend and a fill pattern each."""
    grouped = bool(values) and isinstance(values[0], (tuple, list))
    series = [{"label": s, "values": list(v)} for s, v in values] if grouped else [{"label": "", "values": list(values)}]
    for s in series:
        if len(s["values"]) != len(categories):
            raise ValueError("each series needs one value for each category")
    flat = [v for s in series for v in s["values"]]
    if y is None and min(flat) < 0:
        raise ValueError("bars below zero need the y axis given: y=(lo, hi, step)")
    ya = _count_axis(flat, y)
    said = []
    for i, cat in enumerate(categories):
        if grouped:
            said.append(f"{cat}: " + ", ".join(f"{s['label']} {_g(s['values'][i])}" for s in series))
        else:
            said.append(f"{cat}: {_g(series[0]['values'][i])}")
    fig = {"kind": "graph"}
    if caption:
        fig["caption"] = caption
    fig.update({"x_label": x_label, "y_label": y_label, "y_min": ya["lo"], "y_max": ya["hi"], "y_ticks": ya["ticks"],
                "bars": _tidy({"categories": [str(c) for c in categories], "series": series, "show_values": show_values})})
    fig["alt"] = alt or ("; ".join(said) + ". These are the bars of a bar chart. " + _axis_words("Vertical", y_label, ya)
                         + (f" Horizontal axis: {x_label}." if x_label else ""))
    return _checked(fig)


def dot_plot(caption, x_label, data, x, *, alt=None):
    """A dot plot: one dot for each value in ``data`` (a list of numbers, or
    a dict of value: how many), stacked above a number line ``x``."""
    xa = _axis(x)
    if isinstance(data, dict):
        counts = sorted(data.items())
    else:
        counts = [(v, list(data).count(v)) for v in sorted(dict.fromkeys(data))]
    counts = [[v, n] for v, n in counts if n]
    said = [f"{n} {'dot' if n == 1 else 'dots'} at {_g(v)}" for v, n in counts]
    fig = {"kind": "graph"}
    if caption:
        fig["caption"] = caption
    fig.update({"x_label": x_label, "x_min": xa["lo"], "x_max": xa["hi"], "x_ticks": xa["ticks"],
                "dots": {"values": counts}})
    fig["alt"] = alt or (_join(said) + ", stacked above a number line (a dot plot). "
                         + _axis_words("Horizontal", x_label, xa))
    return _checked(fig)


def five_number(data):
    """Minimum, first quartile, median, third quartile and maximum of a list,
    with the quartiles taken as the medians of the lower and upper halves
    (the median itself left out when the count is odd), as AP Statistics and
    the SAT do."""
    d = sorted(data)
    n = len(d)

    def med(v):
        m = len(v)
        return v[m // 2] if m % 2 else (v[m // 2 - 1] + v[m // 2]) / 2
    return d[0], med(d[:n // 2]), med(d), med(d[(n + 1) // 2:]), d[-1]


def boxplot(caption, x_label, boxes, x, *, alt=None):
    """Box plots on one shared axis. ``boxes`` is a list of
    ``(label, (min, q1, median, q3, max))`` or
    ``(label, (min, q1, median, q3, max), [outliers])``; the whiskers run to
    ``min`` and ``max`` and each outlier is an open circle."""
    xa = _axis(x)
    out, said = [], []
    for b in boxes:
        label, (lo, q1, med, q3, hi) = b[0], b[1]
        outliers = list(b[2]) if len(b) > 2 else []
        out.append(_tidy({"label": label, "min": lo, "q1": q1, "median": med, "q3": q3, "max": hi, "outliers": outliers}))
        said.append(f"{label or 'Box plot'}: minimum {_g(lo)}, first quartile {_g(q1)}, median {_g(med)}, third quartile "
                    f"{_g(q3)}, maximum {_g(hi)}"
                    + (f", {'outliers' if len(outliers) > 1 else 'an outlier'} at {_join(_g(o) for o in outliers)}"
                       if outliers else "") + ".")
    fig = {"kind": "graph"}
    if caption:
        fig["caption"] = caption
    fig.update({"x_label": x_label, "x_min": xa["lo"], "x_max": xa["hi"], "x_ticks": xa["ticks"], "boxes": out})
    fig["alt"] = alt or (" ".join(said) + " Box plots on one axis. " + _axis_words("Horizontal", x_label, xa))
    return _checked(fig)


# =========================================================================== diagram elements

def _style(fill=None, stroke=None, solid=False, hatch=False, dashed=False, size=None, color=None, line_width=None, weight=None):
    return {"fill": fill, "stroke": stroke, "solid": solid, "hatch": hatch, "dashed": dashed, "size": size, "color": color,
            "line_width": line_width, "weight": weight}


def rect(x, y, w, h, label="", *, r=None, **style):
    """A rectangle (rounded with ``r``), with a label centered in it."""
    return _tidy({"type": "rect", "x": x, "y": y, "w": w, "h": h, "r": r, "label": label, **_style(**style)})


def circle(cx, cy, r, label="", **style):
    return _tidy({"type": "circle", "cx": cx, "cy": cy, "r": r, "label": label, **_style(**style)})


def ellipse(cx, cy, rx, ry, label="", **style):
    return _tidy({"type": "ellipse", "cx": cx, "cy": cy, "rx": rx, "ry": ry, "label": label, **_style(**style)})


def polygon(points, label="", *, label_at=None, label_width=None, **style):
    return _tidy({"type": "polygon", "points": [list(p) for p in points], "label": label,
                  "label_at": list(label_at) if label_at else None, "label_width": label_width, **_style(**style)})


def segment(a, b, **style):
    """A straight line from ``a`` to ``b``."""
    return _tidy({"type": "line", "from": list(a), "to": list(b), **_style(**style)})


def polyline(points, *, smooth=False, **style):
    return _tidy({"type": "polyline", "points": [list(p) for p in points], "smooth": smooth, **_style(**style)})


def arrow(a, b, label="", *, bend=None, via=None, heads=None, label_t=None, label_offset=None, label_width=None, **style):
    """An arrow from ``a`` to ``b``: straight, curved (``bend`` units to the
    left of its direction) or elbowed through ``via`` points. ``heads`` is
    "end" (default), "start", "both" or "none". The label sits on the arrow
    at ``label_t`` (0 to 1, default half-way), moved by ``label_offset``."""
    return _tidy({"type": "arrow", "from": list(a), "to": list(b), "label": label, "bend": bend or None,
                  "via": [list(p) for p in via] if via else None, "heads": heads, "label_t": label_t,
                  "label_offset": list(label_offset) if label_offset else None, "label_width": label_width,
                  **_style(**style)})


def arc(cx, cy, r, start, sweep, label="", *, heads=None, **style):
    """Part of a circle's edge, from angle ``start`` through ``sweep``
    degrees (counter-clockwise from "to the right"; 90 is up)."""
    return _tidy({"type": "arc", "cx": cx, "cy": cy, "r": r, "start": start, "sweep": sweep, "label": label, "heads": heads,
                  **_style(**style)})


def wedge(cx, cy, r, start, sweep, label="", *, r_inner=None, label_r=None, label_width=None, **style):
    """A sector of a circle, or of a ring when ``r_inner`` is set."""
    return _tidy({"type": "wedge", "cx": cx, "cy": cy, "r": r, "r_inner": r_inner, "start": start, "sweep": sweep,
                  "label": label, "label_r": label_r, "label_width": label_width, **_style(**style)})


def text(x, y, words, *, anchor=None, max_width=None, halo=False, **style):
    """Words centered on a point (or starting or ending there with
    ``anchor="start"`` or ``"end"``). ``size`` is "xs", "s", "m" or "l"."""
    return _tidy({"type": "text", "x": x, "y": y, "text": words, "anchor": anchor, "max_width": max_width, "halo": halo,
                  **_style(**style)})


def band(y, h, label="", *, note="", x=None, w=None, **style):
    """A level layer across the figure, with a label and a note at the right."""
    return _tidy({"type": "band", "y": y, "h": h, "x": x, "w": w, "label": label, "note": note, **_style(**style)})


def dots(points, *, r=3, fill="accent", hollow=False, shape=None):
    """A cluster of particles, one at each point."""
    return _tidy({"type": "dots", "points": [[_num(p[0], 1), _num(p[1], 1)] for p in points], "r": r, "fill": fill,
                  "hollow": hollow, "shape": shape})


def _part(kind, a, b, label="", **extra):
    return _tidy({"type": kind, "from": list(a), "to": list(b), "label": label, **extra})


def resistor(a, b, label="", **kw):
    return _part("resistor", a, b, label, **kw)


def battery(a, b, label="", **kw):
    """A cell: ``a`` is the negative terminal, ``b`` the positive one."""
    return _part("battery", a, b, label, **kw)


def capacitor(a, b, label="", **kw):
    return _part("capacitor", a, b, label, **kw)


def switch(a, b, label="", *, closed=False, **kw):
    return _part("switch", a, b, label, closed=closed, **kw)


def bulb(a, b, label="", **kw):
    return _part("bulb", a, b, label, **kw)


def ammeter(a, b, label="", **kw):
    return _part("ammeter", a, b, label, **kw)


def voltmeter(a, b, label="", **kw):
    return _part("voltmeter", a, b, label, **kw)


def force(at, angle, length, label="", **style):
    """A force arrow from ``at``, ``length`` units long, pointing along
    ``angle`` (degrees counter-clockwise from "to the right"; 90 is up)."""
    return _tidy({"type": "force", "from": list(at), "angle": angle, "length": length, "label": label, **_style(**style)})


def male(x, y, *, filled=False, half=False, label="", size=None):
    """A pedigree square: ``filled`` for affected, ``half`` for a carrier."""
    return _tidy({"type": "male", "x": x, "y": y, "filled": filled, "half": half, "label": label, "size": size})


def female(x, y, *, filled=False, half=False, label="", size=None):
    """A pedigree circle."""
    return _tidy({"type": "female", "x": x, "y": y, "filled": filled, "half": half, "label": label, "size": size})


def diagram(elements, *, alt, height, width=W, caption=None):
    """A diagram from a list of elements, drawn in order (later ones on top).
    The canvas is ``width`` by ``height`` units; keep ``width`` at 300 so
    that a unit is about a pixel and text fits as planned. ``alt`` must say
    everything the question needs."""
    fig = {"kind": "diagram"}
    if caption:
        fig["caption"] = caption
    fig.update({"width": width, "height": _num(height, 1), "elements": list(elements), "alt": alt})
    return _checked(fig)


# --------------------------------------------------------------------------- geometry for the layouts

def _rect_edge(box, toward, gap=0.0):
    """Where the line from the center of ``box`` (cx, cy, w, h) toward a
    point leaves the box, moved ``gap`` further out."""
    cx, cy, w, h = box
    dx, dy = toward[0] - cx, toward[1] - cy
    if dx == 0 and dy == 0:
        return cx, cy
    t = min((w / 2) / abs(dx) if dx else math.inf, (h / 2) / abs(dy) if dy else math.inf)
    d = math.hypot(dx, dy)
    return cx + dx * t + dx / d * gap, cy + dy * t + dy / d * gap


def _circle_edge(c, r, toward, gap=0.0):
    dx, dy = toward[0] - c[0], toward[1] - c[1]
    d = math.hypot(dx, dy) or 1
    return c[0] + dx / d * (r + gap), c[1] + dy / d * (r + gap)


def _r(p):
    return [_num(p[0], 1), _num(p[1], 1)]


def _route(ca, cb, edge_a, edge_b, others, bend=0.0):
    """Where to draw an arrow between two shapes so that it keeps clear of
    the other boxes: its start, its end and how far it bows.

    ``ca`` and ``cb`` are the shapes' centers; ``edge_a(toward)`` and
    ``edge_b(toward)`` give the point where a line from the center toward a
    target leaves each shape; ``others`` are boxes (cx, cy, w, h) to avoid.
    A straight arrow is kept when nothing is in its way; otherwise the
    smallest bow that clears the boxes is chosen."""
    d = math.hypot(cb[0] - ca[0], cb[1] - ca[1]) or 1.0
    ux, uy = (cb[0] - ca[0]) / d, (cb[1] - ca[1]) / d

    def ends(b):
        if not b:
            return edge_a(cb), edge_b(ca)
        control = ((ca[0] + cb[0]) / 2 + uy * 2 * b, (ca[1] + cb[1]) / 2 - ux * 2 * b)
        return edge_a(control), edge_b(control)

    def blocked(p, q, b):
        length = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
        vx, vy = (q[0] - p[0]) / length, (q[1] - p[1]) / length
        cx, cy = (p[0] + q[0]) / 2 + vy * 2 * b, (p[1] + q[1]) / 2 - vx * 2 * b
        n = 0
        for i in range(1, 30):
            t = i / 30
            x = (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * cx + t * t * q[0]
            y = (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * cy + t * t * q[1]
            n += sum(1 for ox, oy, ow, oh in others if abs(x - ox) <= ow / 2 + 4 and abs(y - oy) <= oh / 2 + 4)
        return n

    tries = [bend] if bend else [0.0] + [sign * size for size in (12.0, 20.0, 30.0, 42.0) for sign in (1, -1)]
    best = None
    for b in tries:
        p, q = ends(b)
        n = blocked(p, q, b)
        if best is None or n < best[0]:
            best = (n, p, q, b)
        if n == 0:
            break
    return best[1], best[2], best[3]


def _direction(angle):
    """Words for a direction given in degrees."""
    a = angle % 360
    names = {0: "to the right", 90: "straight up", 180: "to the left", 270: "straight down"}
    if a in names:
        return names[a]
    if a < 90:
        return f"up and to the right, {_g(a)}° above the horizontal"
    if a < 180:
        return f"up and to the left, {_g(180 - a)}° above the horizontal"
    if a < 270:
        return f"down and to the left, {_g(a - 180)}° below the horizontal"
    return f"down and to the right, {_g(360 - a)}° below the horizontal"


# =========================================================================== free-body diagram

def free_body(forces, *, body="", shape="box", surface=None, caption=None, alt=None):
    """A free-body diagram: a box (or a dot, ``shape="dot"``) with a labeled
    arrow for each force.

    ``forces`` is a list of ``(label, angle)`` or ``(label, angle, size)``:
    the angle is in degrees counter-clockwise from "to the right" (90 is up)
    and sizes set the arrows' relative lengths (the largest is the longest;
    equal sizes give equal arrows). ``surface`` is "floor", or the angle in
    degrees of an incline the box rests on (the box is tilted to match)."""
    forces = [(f[0], f[1], f[2] if len(f) > 2 else 1.0) for f in forces]
    big = max(s for _, _, s in forces)
    tilt = float(surface) if isinstance(surface, (int, float)) else 0.0
    height = 224.0
    cx, cy, bw, bh = W / 2, height / 2, 46.0, 34.0
    if shape == "dot":
        bw = bh = 10.0
    # The app writes each force's name just past its arrowhead. Find the
    # longest arrows that still leave every name inside the canvas.
    scale, starts = 70.0, []
    for label, angle, s in forces:
        a = math.radians(angle)
        ux, uy = math.cos(a), -math.sin(a)
        lw, lh = text_width(label), 14.0
        start = 5.0 if shape == "dot" else math.hypot(*_rect_edge((0, 0, bw, bh), (ux, uy)))
        along = 5 + (abs(ux) * lw + abs(uy) * lh) / 2        # from the arrowhead to the middle of the name
        room = math.inf
        if abs(ux) > 1e-6:
            room = min(room, (W / 2 - 4 - lw / 2) / abs(ux))
        if abs(uy) > 1e-6:
            room = min(room, (height / 2 - 4 - lh / 2) / abs(uy))
        if room - start - along < 22:
            raise ValueError(f"the force name {label!r} is too long to sit beside its arrow; use a symbol and say in the "
                             "prompt what it stands for")
        starts.append(start)
        scale = min(scale, (room - start - along) / (s / big))
    els = []
    if surface is not None:
        t = math.radians(tilt)
        nx, ny = -math.sin(t), -math.cos(t)                  # out of the surface, on a canvas whose y runs down
        base = (cx - nx * bh / 2, cy - ny * bh / 2)
        ax, ay = math.cos(t), -math.sin(t)
        p0, p1 = (base[0] - ax * 96, base[1] - ay * 96), (base[0] + ax * 96, base[1] + ay * 96)
        els.append(segment(_r(p0), _r(p1), line_width=2.2))
        for i in range(-4, 5):                               # hatching under the surface
            hx, hy = base[0] + ax * i * 22, base[1] + ay * i * 22
            els.append(segment(_r((hx, hy)), _r((hx - ax * 7 - nx * 7, hy - ay * 7 - ny * 7)), stroke="muted", line_width=1.2))
        if tilt:
            els.append(segment(_r(p0), _r((p1[0], p0[1])), stroke="muted", dashed=True, line_width=1.2))
            els.append(arc(_num(p0[0], 1), _num(p0[1], 1), 34, 0, tilt, f"{_g(tilt)}°", stroke="muted"))
    if shape == "dot":
        els.append(circle(cx, cy, 5, fill="ink", solid=True))
    else:
        t = math.radians(tilt)
        corners = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            lx, ly = sx * bw / 2, sy * bh / 2
            corners.append(_r((cx + lx * math.cos(t) + ly * math.sin(t), cy - lx * math.sin(t) + ly * math.cos(t))))
        els.append(polygon(corners, body if text_width(body) < bw - 6 else "", fill="muted"))
    said = []
    for (label, angle, s), start in zip(forces, starts):
        a = math.radians(angle)
        ux, uy = math.cos(a), -math.sin(a)
        els.append(force(_r((cx + ux * start, cy + uy * start)), angle, _num(scale * s / big, 1), label))
        said.append(f"{label} points {_direction(angle)}")
    sizes = sorted(dict.fromkeys(s for _, _, s in forces))
    if len(sizes) == 1:
        lengths = "All the arrows are the same length." if len(forces) > 1 else ""
    else:
        order = sorted(forces, key=lambda f: -f[2])
        groups = []
        for f in order:
            if groups and groups[-1][0] == f[2]:
                groups[-1][1].append(f[0])
            else:
                groups.append((f[2], [f[0]]))
        lengths = "By arrow length, longest first: " + "; then ".join(_join(g[1]) + (" (equal)" if len(g[1]) > 1 else "")
                                                                     for g in groups) + "."
    where = {None: "", "floor": " It rests on a level surface."}.get(
        surface, f" It rests on a slope that rises to the right at {_g(tilt)}° to the horizontal.")
    thing = "an object" if shape == "dot" else "a box"
    if body:
        thing = f"the {'object' if shape == 'dot' else 'box'} marked {body}"
    described = "; ".join(said) + f". These are the forces on {thing}, drawn as arrows from it.{where} {lengths}".rstrip()
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== circuits

def parallel(*branches):
    """A parallel section for :func:`circuit`: each branch is a part or a
    list of parts in series."""
    return ("parallel", [list(b) if isinstance(b, list) else [b] for b in branches])


_PART_NAMES = {"resistor": "a resistor", "battery": "a battery", "capacitor": "a capacitor", "switch": "a switch",
               "bulb": "a bulb", "ammeter": "an ammeter", "voltmeter": "a voltmeter"}
_PART_MAKERS = {"resistor": resistor, "battery": battery, "capacitor": capacitor, "switch": switch, "bulb": bulb,
                "ammeter": ammeter, "voltmeter": voltmeter}


def _part_words(part):
    kind, label = part[0], part[1] if len(part) > 1 else ""
    opts = part[2] if len(part) > 2 else {}
    if kind == "switch":
        name = "a closed switch" if opts.get("closed") else "an open switch"
    else:
        name = _PART_NAMES[kind]
    return f"{name} ({label})" if label else name


def circuit(loop, *, source=("battery", "12 V"), bottom=(), caption=None, alt=None):
    """A circuit drawn as one loop: the source on the left, the parts of
    ``loop`` in order along the top, and ``bottom`` parts on the return wire.

    A part is ``(kind, label)`` or ``(kind, label, {"closed": True})`` with
    kind "resistor", "bulb", "capacitor", "switch", "ammeter", "voltmeter" or
    "battery". :func:`parallel` makes a section whose branches are drawn one
    above the other, so ``[("resistor", "R1"), parallel(("resistor", "R2"),
    ("resistor", "R3"))]`` is R1 in series with R2 and R3 in parallel. A
    voltmeter across a part is a parallel section of the two."""
    for part in list(loop) + list(bottom):
        if part[0] != "parallel" and part[0] not in _PART_MAKERS:
            raise ValueError(f"unknown circuit part {part[0]!r}")

    def width_of(stage, unit):
        if stage[0] == "parallel":
            return max(len(b) for b in stage[1]) * unit + 20
        return unit

    src_label = source[1] if len(source) > 1 else ""
    left = max(26.0, text_width(src_label, 10.5) + 20)
    right = W - 22.0
    room = right - left
    unit = 62.0
    for stages in (loop, bottom):
        if stages:
            cells = sum(max(len(b) for b in s[1]) if s[0] == "parallel" else 1 for s in stages)
            fixed = sum(20 for s in stages if s[0] == "parallel") + 8 * (len(stages) + 1)
            unit = min(unit, (room - fixed) / cells)
    if unit < 46:
        raise ValueError("too many parts side by side for a phone-width circuit; move some to bottom= or split the figure")
    gap = 42.0
    top_spread = max([(len(s[1]) - 1) * gap / 2 for s in loop if s[0] == "parallel"] or [0])
    bot_spread = max([(len(s[1]) - 1) * gap / 2 for s in bottom if s[0] == "parallel"] or [0])
    y_top = 30 + top_spread
    y_bot = max(y_top + 74, y_top + top_spread + bot_spread + 52)
    height = y_bot + bot_spread + (26 if bottom else 12)
    els = []

    def lay(stages, y, x_from, x_to):
        """Parts along a rail from x_from to x_to (either direction)."""
        sign = 1 if x_to > x_from else -1
        total = sum(width_of(s, unit) for s in stages)
        slack = (abs(x_to - x_from) - total) / (len(stages) + 1)
        x = x_from
        for stage in stages:
            nxt = x + sign * slack
            els.append(segment(_r((x, y)), _r((nxt, y))))
            x = nxt
            w = width_of(stage, unit)
            if stage[0] == "parallel":
                branches = stage[1]
                ys = [y + (j - (len(branches) - 1) / 2) * gap for j in range(len(branches))]
                a, b = x, x + sign * w
                for end in (a, b):
                    els.append(segment(_r((end, ys[0])), _r((end, ys[-1]))))
                    els.append(circle(_num(end, 1), _num(y, 1), 2.6, fill="ink", solid=True))
                for branch, by in zip(branches, ys):
                    inner = (w - 20) / len(branch)
                    bx = a + sign * 10
                    els.append(segment(_r((a, by)), _r((bx, by))))
                    for part in branch:
                        opts = part[2] if len(part) > 2 else {}
                        els.append(_PART_MAKERS[part[0]](_r((bx, by)), _r((bx + sign * inner, by)),
                                                         part[1] if len(part) > 1 else "", **opts))
                        bx += sign * inner
                    els.append(segment(_r((bx, by)), _r((b, by))))
            else:
                opts = stage[2] if len(stage) > 2 else {}
                els.append(_PART_MAKERS[stage[0]](_r((x, y)), _r((x + sign * w, y)), stage[1] if len(stage) > 1 else "",
                                                  **opts))
            x += sign * w
        els.append(segment(_r((x, y)), _r((x_to, y))))

    lay(list(loop), y_top, left, right)
    els.append(segment(_r((right, y_top)), _r((right, y_bot))))
    lay(list(bottom), y_bot, right, left)
    src_opts = source[2] if len(source) > 2 else {}
    els.append(_PART_MAKERS[source[0]](_r((left, y_bot)), _r((left, y_top)), src_label, **src_opts))

    def words(stages):
        said = []
        for stage in stages:
            if stage[0] == "parallel":
                branches = [_join([_part_words(p) for p in b], "then") for b in stage[1]]
                said.append(f"a parallel section with {len(branches)} branches (" + "; ".join(
                    f"branch {i + 1}: {b}" for i, b in enumerate(branches)) + ")")
            else:
                said.append(_part_words(stage))
        return said
    parts = words(list(loop)) + words(list(bottom))
    src = _part_words(source)
    described = (f"{src[0].upper()}{src[1:]} drives one loop. Going round from its positive terminal, in series: "
                 + "; then ".join(parts) + "; then back to the source.")
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== boxes joined by arrows

def _node_boxes(rows, *, y0, row_gap, size=12, pad_x=8, min_w=38):
    """Size and place rows of labeled boxes, each row spread across the
    width. Returns {name: (cx, cy, w, h, label)} and the bottom of the rows."""
    boxes, y = {}, y0
    for row in rows:
        n = len(row)
        cell = (W - 8) / n
        blocks = [_block(name, cell - 10 - 2 * pad_x, size) for name in row]
        h = max(b[2] for b in blocks) + 12
        for i, (name, (label, tw, _)) in enumerate(zip(row, blocks)):
            w = max(min_w, min(cell - 10, tw + 2 * pad_x))
            boxes[name] = (_num(4 + cell * (i + 0.5), 1), _num(y + h / 2, 1), _num(w, 1), _num(h, 1), label)
        y += h + row_gap
    return boxes, y - row_gap


def food_web(levels, flows, *, caption=None, alt=None):
    """A food web. ``levels`` lists the organisms from the bottom of the web
    up (producers first), one list for each level; ``flows`` is a list of
    ``(eaten, eater)`` pairs, each drawn as an arrow from what is eaten to
    what eats it (the direction energy moves).

    Put organisms that feed on each other under one another: arrows are
    straight, and one that has to cross a third box is hard to follow."""
    names = [n for level in levels for n in level]
    for a, b in flows:
        if a not in names or b not in names:
            raise ValueError(f"food web arrow uses an unknown organism: {a!r} -> {b!r}")
    boxes, bottom = _node_boxes(list(reversed([list(l) for l in levels])), y0=8, row_gap=44)
    els = []
    for name in names:
        cx, cy, w, h, label = boxes[name]
        els.append(rect(_num(cx - w / 2, 1), _num(cy - h / 2, 1), w, h, label, r=8, fill=HUES[_level_of(levels, name) % 4]))
    for a, b in flows:
        ba, bb = boxes[a][:4], boxes[b][:4]
        others = [boxes[n][:4] for n in names if n not in (a, b)]
        start, end, bend = _route(ba[:2], bb[:2], lambda t: _rect_edge(ba, t, 2), lambda t: _rect_edge(bb, t, 3), others)
        els.append(arrow(_r(start), _r(end), bend=_num(bend, 1) or None))
    eaten = []
    for name in names:
        eaters = [b for a, b in flows if a == name]
        if eaters:
            eaten.append(f"{name} is eaten by {_join(eaters)}")
    described = ("; ".join(eaten) + ". Each arrow of this food web points from what is eaten to what eats it. "
                 + "From the bottom level up: " + "; ".join(_join(l) for l in levels) + ".")
    return diagram(els, alt=alt or described, height=bottom + 8, caption=caption)


def _level_of(levels, name):
    for i, level in enumerate(levels):
        if name in level:
            return i
    return 0


def cycle(boxes, arrows, *, positions=None, caption=None, alt=None, box_width=96):
    """Boxes joined by labeled arrows: a nutrient cycle, a circular-flow
    model, any system of stores and flows.

    ``boxes`` is a list of names; ``arrows`` a list of ``(from, to, label)``
    (or ``(from, to, label, {"label_t": 0.3})`` to slide a label along its
    arrow). Boxes are placed round a ring in the order given, starting at
    the top and going clockwise, unless ``positions`` gives each a
    ``(column, row)`` on a grid. Two arrows between the same pair of boxes
    bow apart."""
    n = len(boxes)
    blocks = {name: _block(name, box_width - 14) for name in boxes}
    size = {name: (max(44, min(box_width, blocks[name][1] + 16)), blocks[name][2] + 12) for name in boxes}
    place = {}
    if positions:
        cols = max(c for c, _ in positions.values()) + 1
        rows = max(r for _, r in positions.values()) + 1
        col_w = (W - 8) / cols
        row_h = 92.0 if rows > 1 else 0
        top = 8 + max(h for _, h in size.values()) / 2
        for name in boxes:
            c, r = positions[name]
            place[name] = (4 + col_w * (c + 0.5), top + r * row_h)
        height = top * 2 + (rows - 1) * row_h
    else:
        max_w = max(w for w, _ in size.values())
        max_h = max(h for _, h in size.values())
        rx = W / 2 - max_w / 2 - 6
        ry = {1: 0, 2: 0, 3: 78, 4: 94, 5: 106, 6: 116}.get(n, 124)
        cy = ry + max_h / 2 + (8 if n != 2 else 30)
        for i, name in enumerate(boxes):
            a = math.radians(90 - 360 * i / n) if n != 2 else math.radians(180 - 180 * i)
            place[name] = (W / 2 + rx * math.cos(a), cy - ry * math.sin(a))
        height = 2 * cy
    els = []
    for i, name in enumerate(boxes):
        (x, y), (w, h) = place[name], size[name]
        els.append(rect(_num(x - w / 2, 1), _num(y - h / 2, 1), _num(w, 1), _num(h, 1), blocks[name][0], r=8,
                        fill=HUES[i % 4]))
    pairs = [(a[0], a[1]) for a in arrows]
    said = []
    for item in arrows:
        a, b, label = item[0], item[1], item[2] if len(item) > 2 else ""
        opts = dict(item[3]) if len(item) > 3 else {}
        if a not in place or b not in place:
            raise ValueError(f"arrow uses an unknown box: {a!r} -> {b!r}")
        both = (b, a) in pairs
        ba, bb = (*place[a], *size[a]), (*place[b], *size[b])
        others = [(*place[n], *size[n]) for n in boxes if n not in (a, b)]
        start, end, bend = _route(place[a], place[b], lambda t: _rect_edge(ba, t, 2), lambda t: _rect_edge(bb, t, 3), others,
                                  opts.pop("bend", 9.0 if both else 0.0))
        dx, dy = place[b][0] - place[a][0], place[b][1] - place[a][1]
        if both and abs(dx) > 2 * abs(dy):
            # side by side: each name goes outside its own bow, above or below the pair
            d = math.hypot(dx, dy)
            opts.setdefault("label_offset", (_num(dy / d * 10, 1), _num(-dx / d * 10, 1)))
        elif both:
            opts.setdefault("label_t", 0.27)                 # each of the pair is named near its own tail
        els.append(arrow(_r(start), _r(end), "\n".join(wrap(label, 112, 10.5, False)), bend=_num(bend, 1) or None, **opts))
        said.append(f"{a} to {b}" + (f" ({label})" if label else ""))
    described = "Arrows: " + "; ".join(said) + ". The boxes of the diagram: " + _join(boxes) + "."
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== layers

def layers(rows, *, shape="stack", caption=None, top="", bottom="", alt=None):
    """Layers from the top down: soil horizons, the atmosphere, rock strata
    (``shape="stack"``), or a pyramid of trophic levels, energy or numbers
    (``shape="pyramid"``, narrowest at the top).

    ``rows`` is a list of labels or ``(label, note)`` pairs, top first; the
    note is a short second piece of text (a height, a depth, an amount).
    ``top`` and ``bottom`` are small captions above and below the stack
    ("Surface", "Bedrock")."""
    rows = [(r, "") if isinstance(r, str) else (r[0], r[1] if len(r) > 1 else "") for r in rows]
    n = len(rows)
    els = []
    y = 4.0
    if top:
        els.append(text(W / 2, y + 7, top, size="s", weight="normal", color="muted"))
        y += 18
    if shape == "pyramid":
        left, right, tier = 8.0, 150.0, 40.0
        mid = (left + right) / 2
        full = right - left
        for i, (label, note) in enumerate(rows):
            w0, w1 = full * i / n, full * (i + 1) / n
            y0, y1 = y + i * tier, y + (i + 1) * tier
            els.append(polygon([_r((mid - w0 / 2, y0)), _r((mid + w0 / 2, y0)), _r((mid + w1 / 2, y1)), _r((mid - w1 / 2, y1))],
                               fill=HUES[i % 4]))
            ym = (y0 + y1) / 2
            els.append(segment(_r((mid + (w0 + w1) / 4 + 3, ym)), _r((right + 8, ym)), stroke="muted", line_width=1.1))
            room = _num(W - right - 14, 1)
            if note:
                els.append(text(right + 12, _num(ym - 7, 1), label, anchor="start", max_width=room))
                els.append(text(right + 12, _num(ym + 8, 1), note, anchor="start", size="s", weight="normal", max_width=room))
            else:
                els.append(text(right + 12, _num(ym, 1), label, anchor="start", max_width=room))
        y += n * tier
    else:
        for i, (label, note) in enumerate(rows):
            room = W - 20 - (text_width(note, 10.5, False) + 14 if note else 0)
            _, _, bh = _block(label, room, 12)
            h = max(30.0, bh + 12)
            els.append(band(_num(y, 1), _num(h, 1), label, note=note, x=4, w=W - 8, fill=HUES[i % 4]))
            y += h
    if bottom:
        els.append(text(W / 2, y + 10, bottom, size="s", weight="normal", color="muted"))
        y += 18
    listed = "; ".join(f"{label}" + (f" ({note})" if note else "") for label, note in rows)
    kind = "A pyramid, narrowest at the top." if shape == "pyramid" else "Layers stacked one on another."
    ends = "".join(f" {where}: {words}." for where, words in (("Above the top", top), ("Below the bottom", bottom)) if words)
    return diagram(els, alt=alt or f"From top to bottom: {listed}. {kind}{ends}", height=y + 4, caption=caption)


# =========================================================================== trees

def node(label, *children, edge=""):
    """A node of a :func:`tree`: its label, its children, and the label of
    the branch that leads to it (a probability, a derived trait)."""
    return {"label": label, "edge": edge, "children": list(children)}


def _leaves(n):
    return [n] if not n["children"] else [l for c in n["children"] for l in _leaves(c)]


def _depth(n):
    return 0 if not n["children"] else 1 + max(_depth(c) for c in n["children"])


def tree(root, *, style="probability", caption=None, alt=None):
    """A branching tree, drawn from the root at the left to the leaves at the
    right. Build it with :func:`node`.

    ``style="probability"``: slanting branches, each carrying its ``edge``
    label (a probability), with the outcome named at its end.
    ``style="cladogram"``: square branches, all leaves in a column at the
    right, and each ``edge`` label written on its branch beside a tick (a
    derived trait)."""
    leaves = _leaves(root)
    depth = _depth(root)
    gap = 30.0 if style == "probability" else 28.0
    ys, k = {}, 0

    def set_y(n):
        nonlocal k
        if not n["children"]:
            ys[id(n)] = 14 + k * gap
            k += 1
        else:
            for c in n["children"]:
                set_y(c)
            ys[id(n)] = sum(ys[id(c)] for c in n["children"]) / len(n["children"])
    set_y(root)
    height = 14 + (len(leaves) - 1) * gap + 14
    els, said = [], []
    if style == "cladogram":
        leaf_w = max(text_width(l["label"]) for l in leaves)
        x_leaf = W - leaf_w - 10
        x0 = 10.0
        step = (x_leaf - x0) / (depth + 0.5)

        def x_of(n, d):
            return x_leaf if not n["children"] else x0 + step * (d + 0.5)

        els.append(segment(_r((x0, ys[id(root)])), _r((x_of(root, 0), ys[id(root)])), line_width=2))

        # A trait is written on its branch when every trait fits on its
        # branch; otherwise the branches carry numbers and a key lists them.
        marked = []

        def fits(n, d):
            ok = True
            for c in n["children"]:
                if c["edge"]:
                    marked.append(c["edge"])
                    ok = ok and text_width(c["edge"], 10.5) <= x_of(c, d + 1) - x_of(n, d) - 8
                ok = fits(c, d + 1) and ok
            return ok
        direct = fits(root, 0)

        def draw(n, d):
            x, y = x_of(n, d), ys[id(n)]
            if not n["children"]:
                els.append(text(_num(x + 5, 1), _num(y, 1), n["label"], anchor="start"))
                return
            cy = [ys[id(c)] for c in n["children"]]
            els.append(segment(_r((x, min(cy))), _r((x, max(cy))), line_width=2))
            if n["label"]:
                els.append(text(_num(x - 4, 1), _num(y - 9, 1), n["label"], anchor="end", size="s", weight="normal",
                                halo=True))
            for c in n["children"]:
                cx_, cy_ = x_of(c, d + 1), ys[id(c)]
                els.append(segment(_r((x, cy_)), _r((cx_, cy_)), line_width=2))
                if c["edge"]:
                    mx = x + min((cx_ - x) / 2, 40 if direct else 16)
                    els.append(segment(_r((mx, cy_ - 4.5)), _r((mx, cy_ + 4.5)), stroke="accent", line_width=2.4))
                    words = c["edge"] if direct else str(marked.index(c["edge"]) + 1)
                    els.append(text(_num(mx, 1), _num(cy_ - 12.5, 1), words, size="s", color="accent"))
                draw(c, d + 1)
        draw(root, 0)
        if marked and not direct:
            height = _key(els, [(i + 1, t) for i, t in enumerate(marked)], height + 2)

        def newick(n):
            return n["label"] if not n["children"] else "[" + ", ".join(newick(c) for c in n["children"]) + "]"

        def traits(n):
            out = []
            for c in n["children"]:
                if c["edge"]:
                    group = c["label"] if not c["children"] else _join([l["label"] for l in _leaves(c)])
                    out.append(f"{c['edge']} on the branch leading to {group}")
                out += traits(c)
            return out
        marks = traits(root)
        described = (f"Branching order, closest relatives bracketed together: {newick(root)}."
                     + (" Marked on branches: " + "; ".join(marks) + "." if marks else "")
                     + " A cladogram drawn from the root at the left to the named groups at the right.")
    else:
        widths = {}

        def measure(n, d):
            widths[d] = max(widths.get(d, 0), text_width(n["label"]) if n["label"] else 4)
            for c in n["children"]:
                measure(c, d + 1)
        measure(root, 0)
        run = (W - 12 - sum(widths.values()) - 6 * depth) / max(depth, 1)
        if run < 34:
            raise ValueError("tree labels are too long for a phone-width tree; shorten them")
        xs, x = {}, 6.0
        for d in range(depth + 1):
            xs[d] = x
            x += widths[d] + 6 + run

        def draw(n, d, path):
            x, y = xs[d], ys[id(n)]
            if n["label"]:
                els.append(text(_num(x, 1), _num(y, 1), n["label"], anchor="start"))
            else:
                els.append(circle(_num(x + 2, 1), _num(y, 1), 2.6, fill="ink", solid=True))
            x_out = x + (text_width(n["label"]) + 4 if n["label"] else 5)
            for c in n["children"]:
                els.append(arrow(_r((x_out, y)), _r((xs[d + 1] - 4, ys[id(c)])), c["edge"], heads="none", size="s",
                                 weight="bold", label_t=0.58))
                step = c["label"] + (f" [{c['edge']}]" if c["edge"] else "")
                draw(c, d + 1, path + [step])
            if not n["children"] and path:
                said.append(", then ".join(path))
        draw(root, 0, [])
        described = ("Paths from left to right, with each branch's label in brackets: " + "; ".join(said) + "."
                     + (f" The tree starts at {root['label']}." if root["label"] else ""))
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== pedigree

_ROMAN = ["I", "II", "III", "IV", "V", "VI"]


def pedigree(generations, couples, *, caption=None, alt=None):
    """A pedigree chart. ``generations`` is a list of rows, oldest first;
    each person is ``(id, sex)`` or ``(id, sex, status)`` with sex "M" or "F"
    and status "affected", "carrier" or "unaffected" (the default).
    ``couples`` is a list of ``(id, id, [children's ids])``.

    Partners must stand next to each other in their row. People are numbered
    from the left within each generation (I-1, I-2, ...), as on an exam."""
    people, order = {}, {}
    xs, ys = {}, {}
    size = 20.0
    row_gap = 64.0
    for g, row in enumerate(generations):
        n = len(row)
        cell = (W - 34) / n
        for i, p in enumerate(row):
            pid, sex = p[0], p[1]
            status = p[2] if len(p) > 2 else "unaffected"
            if sex not in ("M", "F") or status not in ("affected", "carrier", "unaffected"):
                raise ValueError(f"pedigree person {pid!r}: sex is M or F; status is affected, carrier or unaffected")
            people[pid] = (sex, status)
            order[pid] = (g, i)
            xs[pid], ys[pid] = 30 + cell * (i + 0.5), 20 + g * row_gap
    els = []
    for g in range(len(generations)):
        els.append(text(10, 20 + g * row_gap, _ROMAN[g], size="m", color="muted"))
    said_parents = []
    for ci, (a, b, kids) in enumerate(couples):
        (ga, ia), (gb, ib) = order[a], order[b]
        if ga != gb or abs(ia - ib) != 1:
            raise ValueError(f"pedigree couple {a!r} and {b!r} must be neighbors in one generation")
        left, right = (a, b) if xs[a] < xs[b] else (b, a)
        y = ys[a]
        els.append(segment(_r((xs[left] + size / 2, y)), _r((xs[right] - size / 2, y))))
        if kids:
            mid = (xs[a] + xs[b]) / 2
            for kid in kids:
                if order[kid][0] != ga + 1:
                    raise ValueError(f"pedigree child {kid!r} must be in the generation below its parents")
            bar = y + row_gap / 2 - 4 + (ci % 3) * 5
            kx = [xs[kid] for kid in kids]
            els.append(segment(_r((mid, y)), _r((mid, bar))))
            els.append(segment(_r((min(kx + [mid]), bar)), _r((max(kx + [mid]), bar))))
            for kid in kids:
                els.append(segment(_r((xs[kid], bar)), _r((xs[kid], ys[kid] - size / 2))))
        said_parents.append(f"{_pid(order, a)} and {_pid(order, b)} are a couple"
                            + (f" with {'children' if len(kids) > 1 else 'child'} {_join(_pid(order, kid) for kid in kids)}"
                               if kids else " with no children shown"))
    said_people = []
    for g, row in enumerate(generations):
        here = []
        for i, p in enumerate(row):
            sex, status = people[p[0]]
            make = male if sex == "M" else female
            els.append(make(_num(xs[p[0]], 1), _num(ys[p[0]], 1), filled=status == "affected", half=status == "carrier",
                            label=str(i + 1), size=size))
            here.append(f"{_ROMAN[g]}-{i + 1} {status} {'male' if sex == 'M' else 'female'}")
        said_people.append(", ".join(here))
    any_carrier = any(s == "carrier" for _, s in people.values())
    key = ("Squares are males and circles are females; a filled symbol is an affected person"
           + (", a half-filled symbol is a carrier" if any_carrier else "") + ".")
    described = ". ".join(said_people) + ". " + ". ".join(said_parents) + ". " + key
    height = 20 + (len(generations) - 1) * row_gap + size / 2 + 22
    return diagram(els, alt=alt or described, height=height, caption=caption)


def _pid(order, pid):
    g, i = order[pid]
    return f"{_ROMAN[g]}-{i + 1}"


# =========================================================================== Venn diagram

def venn(sets, regions, *, caption=None, alt=None, size="m"):
    """A Venn diagram of two or three sets. ``sets`` are their names;
    ``regions`` maps a region to the text written in it. The keys are "A",
    "B" (and "C") for the part of one set that is in no other, "AB", "AC",
    "BC", "ABC" for overlaps, and "outside" for the part in none; A is the
    first set, B the second. Leave a key out to leave that region blank."""
    n = len(sets)
    if n not in (2, 3):
        raise ValueError("a Venn diagram here has two or three sets")
    els = []
    px = 10.5 if size == "s" else 12
    if n == 2:
        r, cy = 76.0, 104.0
        centers = [(108.0, cy), (192.0, cy)]
        spots = {"A": (68, cy, 62, 90), "B": (232, cy, 62, 90), "AB": (150, cy, 50, 80)}
        names = [(72, 14), (228, 14)]
        height = 196.0
    else:
        r = 66.0
        centers = [(108.0, 100.0), (192.0, 100.0), (150.0, 172.0)]
        spots = {"A": (74, 84, 56, 60), "B": (226, 84, 56, 60), "C": (150, 206, 70, 44), "AB": (150, 72, 40, 40),
                 "AC": (104, 152, 36, 30), "BC": (196, 152, 36, 30), "ABC": (150, 122, 38, 30)}
        names = [(56, 20), (244, 20), (150, 249)]
        height = 264.0
    has_outside = bool(regions.get("outside"))
    if has_outside:
        els.append(rect(3, 3, W - 6, height - 6, r=6, stroke="muted"))
    for i, (cx, cy_) in enumerate(centers):
        els.append(circle(cx, cy_, r, fill=("accent", "teal", "amber")[i]))
    for (cx, cy_) in centers:
        els.append(circle(cx, cy_, r))
    for i, name in enumerate(sets):
        els.append(text(names[i][0], names[i][1], name, max_width=130))
    for key, (x, y, room, tall) in spots.items():
        words = regions.get(key)
        if words:
            block, bw_, bh_ = _block(str(words), room, px, False)
            if bw_ > room + 2 or bh_ > tall:
                raise ValueError(f"Venn region {key} has room for about {int(room / (px * 0.57))} characters a line and "
                                 f"{int(tall // (px * 1.15))} lines; {words!r} does not fit. Use a number or a short word.")
            els.append(text(x, y, block, size=size, weight="normal"))
    if has_outside:
        els.append(text(W - 10, height - 16, str(regions["outside"]), anchor="end", size=size, weight="normal"))
    said = []
    label = dict(zip("ABC", sets))
    for key in ("A", "B", "C", "AB", "AC", "BC", "ABC"):
        if key in regions and all(k in label for k in key):
            inside = [label[k] for k in key]
            others = [label[k] for k in "ABC"[:n] if k not in key]
            where = (f"In {inside[0]} only" if len(key) == 1 else
                     f"In {_join(inside)}" + (f" but not {_join(others, 'or')}" if others and n == 3 else ""))
            if len(key) == n:
                where = f"In {'both' if n == 2 else 'all three'}"
            said.append(f"{where}: {regions[key]}")
    if has_outside:
        said.append(f"Outside {'both' if n == 2 else 'all three'} circles: {regions['outside']}")
    described = ". ".join(said) + f". A Venn diagram of {_join(sets)}, drawn as overlapping circles."
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== network

def network(nodes, edges, *, positions=None, directed=False, caption=None, alt=None):
    """Labeled nodes joined by edges: a computer network, a graph of
    routes, a social network. ``edges`` is a list of ``(a, b)`` or
    ``(a, b, label)`` (a weight, a distance). Nodes sit on a ring in the
    order given unless ``positions`` gives each a ``(column, row)``."""
    n = len(nodes)
    r = max(13.0, max(text_width(str(name)) for name in nodes) / 2 + 6)
    place = {}
    if positions:
        cols = max(c for c, _ in positions.values()) + 1
        rows = max(rw for _, rw in positions.values()) + 1
        col_w = (W - 2 * r - 12) / max(cols - 1, 1)
        row_h = min(78.0, col_w) if rows > 1 else 0
        for name in nodes:
            c, rw = positions[name]
            place[name] = (6 + r + col_w * c if cols > 1 else W / 2, 8 + r + rw * row_h)
        height = 16 + 2 * r + (rows - 1) * row_h
    else:
        ry = {1: 0, 2: 0, 3: 56, 4: 66, 5: 80}.get(n, 92)
        rx = min(W / 2 - r - 8, ry * 1.35 if ry else 90)
        cy = ry + r + 8
        for i, name in enumerate(nodes):
            a = math.radians(90 - 360 * i / n) if n != 2 else math.radians(180 - 180 * i)
            place[name] = (W / 2 + rx * math.cos(a), cy - ry * math.sin(a))
        height = 2 * cy
    els, said = [], []
    for e in edges:
        a, b, label = e[0], e[1], str(e[2]) if len(e) > 2 else ""
        if a not in place or b not in place:
            raise ValueError(f"edge uses an unknown node: {a!r}, {b!r}")
        others = [(*place[m], 2 * r, 2 * r) for m in nodes if m not in (a, b)]
        ca, cb = place[a], place[b]
        p, q, bend = _route(ca, cb, lambda t: _circle_edge(ca, r, t, 1), lambda t: _circle_edge(cb, r, t, 3 if directed else 1),
                            others)
        els.append(arrow(_r(p), _r(q), label, heads="end" if directed else "none", weight="bold",
                         bend=_num(bend, 1) or None))
        said.append(f"{a} {'to' if directed else 'and'} {b}" + (f" ({label})" if label else ""))
    for i, name in enumerate(nodes):
        x, y = place[name]
        els.append(circle(_num(x, 1), _num(y, 1), _num(r, 1), str(name), fill="accent"))
    described = (("Arrows run from " if directed else "Lines join ") + "; ".join(said)
                 + f". The {n} nodes are {_join(nodes)}.")
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== flowchart

def flowchart(steps, links, *, columns=None, caption=None, alt=None):
    """A flowchart. ``steps`` is a list of ``(id, kind, text)``, drawn top to
    bottom in the order given, with kind "start", "end" (rounded), "process"
    (a box), "decision" (a diamond) or "io" (a slanted box). ``links`` is a
    list of ``(from, to)`` or ``(from, to, label)``.

    Steps stand in one column unless ``columns`` moves some: ``{"id": 1}``
    puts a step in the second column, level with its place in the list
    (``{"id": (1, 2)}`` gives column and row). A link to a step that is not
    the next one down the same column is drawn round the side."""
    columns = columns or {}
    place, ncols = {}, 1
    for i, (sid, _, _) in enumerate(steps):
        c = columns.get(sid, 0)
        place[sid] = c if isinstance(c, tuple) else (c, i)
        ncols = max(ncols, place[sid][0] + 1)
    lane = 22.0
    col_w = (W - lane - 6) / ncols
    max_w = min(190.0, col_w - 14)
    boxes, row_h = {}, {}
    for sid, kind, words in steps:
        room = max_w * (0.62 if kind == "decision" else 1) - 16
        label, tw, th = _block(words, room, 12)
        if kind == "decision":
            w, h = min(max_w, tw * 1.55 + 26), th * 1.5 + 26
        else:
            w, h = min(max_w, max(64.0, tw + 22)), th + 14
        boxes[sid] = [0, 0, w, h, label, kind]
        row = place[sid][1]
        row_h[row] = max(row_h.get(row, 0), h)
    rows = sorted(row_h)
    y, row_y = 6.0, {}
    for row in rows:
        row_y[row] = y + row_h[row] / 2
        y += row_h[row] + 30
    height = y - 30 + 8
    for sid in boxes:
        c, row = place[sid]
        boxes[sid][0] = lane + col_w * (c + 0.5)
        boxes[sid][1] = row_y[row]
    els = []
    for sid, kind, _ in steps:
        cx, cy, w, h, label, _ = boxes[sid]
        x0, y0 = _num(cx - w / 2, 1), _num(cy - h / 2, 1)
        if kind == "decision":
            els.append(polygon([_r((cx, cy - h / 2)), _r((cx + w / 2, cy)), _r((cx, cy + h / 2)), _r((cx - w / 2, cy))],
                               label, fill="amber", label_width=_num(w * 0.62, 1)))
        elif kind == "io":
            els.append(polygon([_r((cx - w / 2 + 9, cy - h / 2)), _r((cx + w / 2, cy - h / 2)), _r((cx + w / 2 - 9, cy + h / 2)),
                                _r((cx - w / 2, cy + h / 2))], label, fill="teal", label_width=_num(w - 22, 1)))
        elif kind in ("start", "end"):
            els.append(rect(x0, y0, _num(w, 1), _num(h, 1), label, r=_num(h / 2, 1), fill="rose"))
        elif kind == "process":
            els.append(rect(x0, y0, _num(w, 1), _num(h, 1), label, r=4, fill="accent"))
        else:
            raise ValueError(f"unknown flowchart step kind {kind!r}")
    side_used = 0
    said = {sid: [] for sid, _, _ in steps}
    for link in links:
        a, b, label = link[0], link[1], link[2] if len(link) > 2 else ""
        if a not in boxes or b not in boxes:
            raise ValueError(f"flowchart link uses an unknown step: {a!r} -> {b!r}")
        (ax, ay, aw, ah, _, _), (bx, by, bw, bh, _, _) = boxes[a], boxes[b]
        (ac, ar), (bc, br) = place[a], place[b]
        if ac == bc and rows.index(br) == rows.index(ar) + 1:
            els.append(arrow(_r((ax, ay + ah / 2)), _r((bx, by - bh / 2 - 1)), label, weight="bold",
                             label_offset=(_num(text_width(label, 10.5) / 2 + 7, 1), -1) if label else None))
        elif ar == br:
            s = 1 if bx > ax else -1
            short = abs(bx - ax) - aw / 2 - bw / 2 < text_width(label, 10.5) + 30
            els.append(arrow(_r((ax + s * aw / 2, ay)), _r((bx - s * (bw / 2 + 1), by)), label, weight="bold",
                             label_offset=(0, -9) if label and short else None))
        elif ac != bc:
            s = 1 if bx > ax else -1
            down = 1 if by > ay else -1
            els.append(arrow(_r((ax, ay + down * ah / 2)), _r((bx - s * (bw / 2 + 1), by)), label,
                             via=[_r((ax, by))], label_t=0.25, weight="bold"))
        else:
            x_lane = lane - 8 - side_used * 9 if ac == 0 else min(ax - aw / 2, bx - bw / 2) - 12 - side_used * 9
            side_used += 1
            els.append(arrow(_r((ax - aw / 2, ay)), _r((bx - bw / 2 - 1, by)), label,
                             via=[_r((x_lane, ay)), _r((x_lane, by))], label_t=0.5, weight="bold"))
        said[a].append((label, b))
    number = {sid: i + 1 for i, (sid, _, _) in enumerate(steps)}
    lines_ = []
    for sid, kind, words in steps:
        outs = said[sid]
        if not outs:
            go = "the chart ends here" if kind == "end" else "no arrow leaves it"
        else:
            go = "; ".join((f"if {label}, go to step {number[b]}" if label else f"go to step {number[b]}") for label, b in outs)
        what = {"decision": "Decision", "io": "Input or output", "start": "Start", "end": "End"}.get(kind, "Do")
        lines_.append(f"Step {number[sid]}. {what}: {words} ({go}).")
    described = " ".join(lines_) + " A flowchart; the steps are numbered here in order from the top."
    return diagram(els, alt=alt or described, height=height, caption=caption)


# =========================================================================== rings and sectors

def _key(els, items, y):
    """A numbered key under a figure; returns the y below it."""
    for num, words in items:
        block, _, bh = _block(words, W - 52, 10.5, False)
        els.append(text(22, _num(y + 7, 1), str(num), size="s"))
        els.append(text(34, _num(y + bh / 2 + 0.5, 1), block, anchor="start", size="s", weight="normal"))
        y += bh + 4
    return y


def rings(labels, *, caption=None, alt=None):
    """Concentric rings, named from the center outward: a city's zones, the
    layers of the Earth, electron shells. Each ring carries a number and a
    key under the figure gives the names (short names, three characters or
    fewer, are written in the rings and need no key)."""
    n = len(labels)
    if n > 6:
        raise ValueError("at most six rings fit at phone width")
    R = 98.0
    cx, cy = W / 2, R + 6
    direct = all(len(str(l)) <= 3 for l in labels)
    els = []
    for i in reversed(range(n)):
        els.append(circle(cx, cy, _num(R * (i + 1) / n, 1), fill="surface"))
        els.append(circle(cx, cy, _num(R * (i + 1) / n, 1), fill=HUES[i % 4]))
    for i, label in enumerate(labels):
        words = str(label) if direct else str(i + 1)
        y = cy if i == 0 else cy - R * (i + 0.5) / n
        els.append(text(cx, _num(y, 1), words, size="m"))
    y = cy + R + 10
    if not direct:
        y = _key(els, [(i + 1, str(l)) for i, l in enumerate(labels)], y)
    described = ("From the center outward: " + "; ".join(f"{i + 1} {l}" for i, l in enumerate(labels))
                 + ". These are concentric rings, one inside the next.")
    return diagram(els, alt=alt or described, height=y + 2, caption=caption)


def sectors(slices, *, center="", caption=None, percent=True, alt=None):
    """A circle cut into sectors, clockwise from the top: a pie chart, or a
    sector model of a city. ``slices`` is a list of ``(label, amount)``;
    each sector's angle is its share of the total. ``center`` names a small
    circle drawn over the middle (a central business district). Sectors are
    numbered, and a key gives each name with its share when ``percent``."""
    total = float(sum(v for _, v in slices))
    R = 92.0
    cx, cy = W / 2, R + 6
    els, start, items, said = [], 90.0, [], []
    n = len(slices)
    for i, (label, v) in enumerate(slices):
        sweep = -360.0 * v / total
        hue = HUES[i % 4] if not (i == n - 1 and i % 4 == 0 and n > 1) else HUES[2]
        els.append(wedge(cx, cy, R, _num(start, 2), _num(sweep, 2), str(i + 1), fill=hue,
                         label_r=_num(R * (0.68 if center else 0.62), 1)))
        start += sweep
        share = f"{_g(round(100 * v / total, 1))}%"
        items.append((i + 1, f"{label}, {share}" if percent else str(label)))
        said.append(f"{i + 1} {label}" + (f" {share}" if percent else f" ({_g(round(360 * v / total))}°)"))
    if center:
        cr = max(18.0, text_width(center, 10.5) / 2 + 5)
        els.append(circle(cx, cy, _num(cr, 1), fill="surface"))
        els.append(circle(cx, cy, _num(cr, 1), center, fill="muted", size="s"))
    y = _key(els, items, cy + R + 10)
    described = ("Clockwise from the top: " + "; ".join(said) + ". A circle divided into sectors"
                 + (f" around a small central circle marked {center}" if center else "") + ".")
    return diagram(els, alt=alt or described, height=y + 2, caption=caption)


# =========================================================================== particle diagrams

_SPECIES = [{"fill": "accent"}, {"fill": "ink", "hollow": True}, {"fill": "amber", "shape": "square"},
            {"fill": "teal", "hollow": True, "shape": "square"}]


def particles(boxes, *, seed=1, radius=4.5, caption=None, alt=None):
    """Particle diagrams: up to three containers side by side, each holding
    a counted number of particles of up to four kinds.

    ``boxes`` is a list of ``(label, {kind: count})`` or
    ``(label, {kind: count}, arrangement)`` with arrangement "random" (a
    gas), "bottom" (settled at the bottom, a liquid) or "grid" (rows, a
    solid). Each kind gets its own symbol (filled circle, open circle,
    filled square, open square), listed in a key under the boxes. The same
    ``seed`` always gives the same picture."""
    if not 1 <= len(boxes) <= 3:
        raise ValueError("one to three boxes fit at phone width")
    kinds = []
    for b in boxes:
        for kind in b[1]:
            if kind not in kinds:
                kinds.append(kind)
    if len(kinds) > len(_SPECIES):
        raise ValueError("at most four kinds of particle")
    rng = random.Random(seed)
    n = len(boxes)
    gap = 12.0
    bw = min(132.0, (W - 8 - gap * (n - 1)) / n)
    bh = 104.0
    x0 = (W - (bw * n + gap * (n - 1))) / 2
    els, said = [], []
    for bi, b in enumerate(boxes):
        label, counts = b[0], b[1]
        how = b[2] if len(b) > 2 else "random"
        left, top = x0 + bi * (bw + gap), 6.0
        els.append(rect(_num(left, 1), top, _num(bw, 1), bh, r=6))
        total = sum(counts.values())
        d = 2 * radius + 2.5
        per_row = int((bw - 10) // d)
        spots = []
        if how == "grid":
            # full rows where the count allows it: 20 particles make 4 rows of 5
            want = min(per_row, max(3, round(math.sqrt(total * 1.5))))
            fits = [c for c in range(3, per_row + 1) if total % c == 0]
            per_row = min(fits, key=lambda c: abs(c - want)) if fits else want
        if how == "grid" or how == "bottom":
            rows_needed = -(-total // per_row)
            for k in range(total):
                row, col = divmod(k, per_row)
                in_row = per_row if row < rows_needed - 1 else total - per_row * (rows_needed - 1)
                jitter = (rng.uniform(-1.2, 1.2), rng.uniform(-1.0, 1.0)) if how == "bottom" else (0, 0)
                start_x = left + bw / 2 - (in_row - 1) * d / 2
                spots.append((start_x + col * d + jitter[0], top + bh - 6 - radius - row * d + jitter[1]))
        else:
            tries = 0
            while len(spots) < total and tries < 6000:
                tries += 1
                p = (rng.uniform(left + radius + 4, left + bw - radius - 4), rng.uniform(top + radius + 4, top + bh - radius - 4))
                if all(math.hypot(p[0] - q[0], p[1] - q[1]) >= d for q in spots):
                    spots.append(p)
            if len(spots) < total:
                raise ValueError(f"box {label!r}: {total} particles do not fit; use fewer or a smaller radius")
        rng.shuffle(spots)
        k = 0
        for kind in kinds:
            c = counts.get(kind, 0)
            if c:
                els.append(dots(spots[k:k + c], r=radius, **_SPECIES[kinds.index(kind)]))
                k += c
        if label:
            els.append(text(_num(left + bw / 2, 1), top + bh + 11, label, size="s"))
        said.append(f"{label or f'Box {bi + 1}'}: " + _join([f"{c} {kind}" for kind, c in counts.items() if c])
                    + {"bottom": ", settled at the bottom", "grid": ", packed in rows"}.get(how, ", spread through the box"))
    y = 6 + bh + (22 if any(b[0] for b in boxes) else 8)
    names = {0: "a filled circle", 1: "an open circle", 2: "a filled square", 3: "an open square"}
    x = 10.0
    row_y = y + 8
    for i, kind in enumerate(kinds):
        w = 16 + text_width(str(kind), 10.5, False) + 14
        if x + w > W - 4 and x > 10:
            x, row_y = 10.0, row_y + 16
        els.append(dots([(x + 5, row_y)], r=radius, **_SPECIES[i]))
        els.append(text(_num(x + 14, 1), _num(row_y, 1), str(kind), anchor="start", size="s", weight="normal"))
        x += w
    key = "; ".join(f"{kind} is {names[i]}" for i, kind in enumerate(kinds))
    described = ". ".join(said) + f". Particle diagram key: {key}."
    return diagram(els, alt=alt or described, height=row_y + 12, caption=caption)


# =========================================================================== validation

_ELEMENTS = {
    # type: (required numeric keys, required point keys, required list-of-points keys)
    "rect": (("x", "y", "w", "h"), (), ()),
    "circle": (("cx", "cy", "r"), (), ()),
    "ellipse": (("cx", "cy", "rx", "ry"), (), ()),
    "polygon": ((), (), ("points",)),
    "line": ((), ("from", "to"), ()),
    "polyline": ((), (), ("points",)),
    "arrow": ((), ("from", "to"), ()),
    "arc": (("cx", "cy", "r", "start", "sweep"), (), ()),
    "wedge": (("cx", "cy", "r", "start", "sweep"), (), ()),
    "text": (("x", "y"), (), ()),
    "band": (("y", "h"), (), ()),
    "dots": ((), (), ("points",)),
    "resistor": ((), ("from", "to"), ()),
    "battery": ((), ("from", "to"), ()),
    "capacitor": ((), ("from", "to"), ()),
    "switch": ((), ("from", "to"), ()),
    "bulb": ((), ("from", "to"), ()),
    "ammeter": ((), ("from", "to"), ()),
    "voltmeter": ((), ("from", "to"), ()),
    "force": ((), ("from",), ()),
    "male": (("x", "y"), (), ()),
    "female": (("x", "y"), (), ()),
}
ELEMENT_TYPES = tuple(_ELEMENTS)
_LINE_STYLES = ("dashed", "dotted", "dashdot", "long", "solid")
_MARKERS = ("circle", "square", "triangle", "diamond")
_COMPASS = ("n", "ne", "e", "se", "s", "sw", "w", "nw")
_GRAPH_KEYS = {"kind", "caption", "alt", "x_label", "y_label", "x_min", "x_max", "y_min", "y_max", "x_ticks", "y_ticks",
               "lines", "points", "guides", "hlines", "vlines", "regions", "notes", "histogram", "bars", "dots", "boxes",
               "legend", "grid"}


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _is_point(p):
    return isinstance(p, (list, tuple)) and len(p) == 2 and all(_is_num(v) for v in p)


def validate(fig):
    """Everything wrong with a figure, as a list of messages (empty when the
    figure is sound). Checks the kind, the ``alt`` description (required for
    graphs and diagrams), that points lie inside the axes or the canvas, and
    that each part is well formed."""
    if not isinstance(fig, dict):
        return ["figure is not an object"]
    kind = fig.get("kind")
    if kind not in KINDS:
        return [f"unknown figure kind {kind!r}"]
    errors = []
    alt = fig.get("alt")
    if kind in ("graph", "diagram"):
        if not isinstance(alt, str) or len(alt.strip()) < 20:
            errors.append(f"{kind} needs an alt description (at least 20 characters)")
    elif alt is not None and not (isinstance(alt, str) and alt.strip()):
        errors.append("alt is empty")
    if "caption" in fig and not (isinstance(fig["caption"], str) and fig["caption"].strip()):
        errors.append("caption is empty")
    if kind == "graph":
        errors += _validate_graph(fig)
    elif kind == "diagram":
        errors += _validate_diagram(fig)
    return errors


def _tick_value(t):
    if isinstance(t, dict):
        return t.get("value")
    if isinstance(t, str):
        try:
            return float(t)
        except ValueError:
            return None
    return t


def _validate_graph(fig):
    errors = []
    for key in fig:
        if key not in _GRAPH_KEYS:
            errors.append(f"graph has an unknown key {key!r}")
    modes = [k for k in ("bars", "dots", "boxes") if k in fig]
    if len(modes) > 1:
        errors.append(f"graph mixes {_join(modes)}; a figure shows one of them")
    xy = not modes
    if modes and any(k in fig for k in ("lines", "regions", "histogram", "hlines", "vlines", "guides", "points")):
        errors.append(f"a graph with {modes[0]} cannot also carry lines, points, regions or a histogram")
    lo_x, hi_x = fig.get("x_min", 0), fig.get("x_max", 10)
    lo_y, hi_y = fig.get("y_min", 0), fig.get("y_max", 10)
    need_x, need_y = "bars" not in fig, "boxes" not in fig and "dots" not in fig
    for name, lo, hi, need in (("x", lo_x, hi_x, need_x), ("y", lo_y, hi_y, need_y)):
        if not need:
            continue
        if not (_is_num(lo) and _is_num(hi)) or lo >= hi:
            errors.append(f"{name} axis range is not valid: {lo!r} to {hi!r}")
            return errors
        if f"{name}_max" not in fig:
            errors.append(f"graph needs {name}_max")
        ticks = fig.get(f"{name}_ticks")
        if not isinstance(ticks, list) or not ticks:
            errors.append(f"graph needs {name}_ticks")
            continue
        for t in ticks:
            v = _tick_value(t)
            if not _is_num(v) or not lo - 1e-9 <= v <= hi + 1e-9:
                errors.append(f"{name} tick {t!r} is outside the axis ({lo} to {hi})")
            if isinstance(t, dict) and not str(t.get("label", "")).strip():
                errors.append(f"{name} tick {t!r} has no label")

    def inside(p):
        return lo_x - 1e-6 <= p[0] <= hi_x + 1e-6 and lo_y - 1e-6 <= p[1] <= hi_y + 1e-6

    names = []
    for i, ln in enumerate(fig.get("lines", ()) if xy else ()):
        if not isinstance(ln, dict):
            errors.append(f"line {i + 1} is not an object")
            continue
        where = f"line {ln.get('label') or i + 1!r}"
        names.append(ln.get("label", ""))
        if ("points" in ln) == ("segments" in ln):
            errors.append(f"{where} needs points or segments (one of them)")
            continue
        segs = ln["segments"] if "segments" in ln else [ln["points"]]
        if not isinstance(segs, list) or not segs:
            errors.append(f"{where} has no points")
            continue
        for seg in segs:
            if not isinstance(seg, list) or len(seg) < 2 or not all(_is_point(p) for p in seg):
                errors.append(f"{where} needs at least two [x, y] points in each piece")
                break
            outside = [p for p in seg if not inside(p)]
            if outside:
                errors.append(f"{where} has a point outside the axes: {outside[0]}")
        if ln.get("style") is not None and ln["style"] not in _LINE_STYLES:
            errors.append(f"{where} has an unknown style {ln['style']!r}")
        if ln.get("arrows") is not None and ln["arrows"] not in ("start", "end", "both"):
            errors.append(f"{where} has an unknown arrows value {ln['arrows']!r}")
        if ln.get("markers") not in (None, True, False) and ln["markers"] not in _MARKERS:
            errors.append(f"{where} has an unknown marker {ln['markers']!r}")
        at = ln.get("label_at")
        if at is not None and at not in ("start", "end", "none") and not (_is_point(at) and inside(at)):
            errors.append(f"{where} has a label_at that is not start, end, none or a point inside the axes")
        if ln.get("color") is not None and ln["color"] not in PALETTE[:5]:
            errors.append(f"{where} has a color that is not in the palette: {ln['color']!r}")
    if fig.get("legend") and any(not n for n in names):
        errors.append("a graph with a legend needs a label on every line")
    for i, p in enumerate(fig.get("points", ()) if xy else ()):
        if not isinstance(p, dict) or not _is_num(p.get("x")) or not _is_num(p.get("y")):
            errors.append(f"point {i + 1} needs numeric x and y")
        elif not inside((p["x"], p["y"])):
            errors.append(f"point {p.get('label') or i + 1!r} is outside the axes: ({p['x']}, {p['y']})")
        elif p.get("label_pos") is not None and p["label_pos"] not in _COMPASS:
            errors.append(f"point {p.get('label') or i + 1!r} has an unknown label_pos {p['label_pos']!r}")
    for key, axis_key, lo, hi in (("hlines", "y", lo_y, hi_y), ("vlines", "x", lo_x, hi_x)):
        for h in fig.get(key, ()) if xy else ():
            if not isinstance(h, dict) or not _is_num(h.get(axis_key)) or not lo <= h[axis_key] <= hi:
                errors.append(f"{key} entry {h!r} is outside the axes or has no {axis_key}")
    for g in fig.get("guides", ()) if xy else ():
        if not isinstance(g, dict) or not _is_num(g.get("x")) or not _is_num(g.get("y")) or not inside((g["x"], g["y"])):
            errors.append(f"guide {g!r} is outside the axes or malformed")
    for n in fig.get("notes", ()) if xy else ():
        if not isinstance(n, dict) or not str(n.get("text", "")).strip() or not _is_num(n.get("x")) or not _is_num(n.get("y")) \
                or not inside((n["x"], n["y"])):
            errors.append(f"note {n!r} needs text and a place inside the axes")
    lines_by_name = {}
    for i, ln in enumerate(fig.get("lines", ()) if xy else ()):
        if isinstance(ln, dict):
            lines_by_name[i] = ln
            if ln.get("label"):
                lines_by_name[ln["label"]] = ln
    for i, r in enumerate(fig.get("regions", ()) if xy else ()):
        where = f"region {r.get('label') or i + 1!r}" if isinstance(r, dict) else f"region {i + 1}"
        if not isinstance(r, dict) or r.get("kind") not in ("under", "between", "polygon"):
            errors.append(f"{where} needs kind under, between or polygon")
            continue
        if r["kind"] == "polygon":
            pts = r.get("points")
            if not isinstance(pts, list) or len(pts) < 3 or not all(_is_point(p) and inside(p) for p in pts):
                errors.append(f"{where} needs three or more points inside the axes")
            continue
        refs = [r.get("line")] if r["kind"] == "under" else list(r.get("lines") or [])
        if len(refs) != (1 if r["kind"] == "under" else 2) or any(ref not in lines_by_name for ref in refs):
            errors.append(f"{where} refers to a line that is not in the graph: {refs!r}")
            continue
        a, b = r.get("from", lo_x), r.get("to", hi_x)
        if not (_is_num(a) and _is_num(b)) or a >= b:
            errors.append(f"{where} needs from < to")
            continue
        for ref in refs:
            ln = lines_by_name[ref]
            if "points" not in ln and "segments" not in ln:
                continue
            pts = [p for seg in (ln["segments"] if "segments" in ln else [ln["points"]]) for p in seg]
            if not all(_is_point(p) for p in pts):
                continue
            xs = [p[0] for p in pts]
            if any(x1 < x0 for x0, x1 in zip(xs, xs[1:])):
                errors.append(f"{where}: line {ref!r} doubles back, so the area beside it is not defined")
            elif a < xs[0] - 1e-6 or b > xs[-1] + 1e-6:
                errors.append(f"{where} runs from {a} to {b}, beyond line {ref!r} ({xs[0]} to {xs[-1]})")
        if r.get("color") is not None and r["color"] not in PALETTE[:5]:
            errors.append(f"{where} has a color that is not in the palette: {r['color']!r}")
    h = fig.get("histogram")
    if h is not None and xy:
        edges, counts = (h.get("edges"), h.get("counts")) if isinstance(h, dict) else (None, None)
        if not isinstance(edges, list) or not isinstance(counts, list) or len(edges) != len(counts) + 1 or not counts \
                or not all(_is_num(v) for v in edges + counts):
            errors.append("histogram needs numeric edges and counts, one more edge than counts")
        else:
            if any(b <= a for a, b in zip(edges, edges[1:])):
                errors.append("histogram edges must increase")
            if edges[0] < lo_x or edges[-1] > hi_x:
                errors.append("histogram edges are outside the horizontal axis")
            if any(c < lo_y or c > hi_y for c in counts):
                errors.append("a histogram bar is outside the vertical axis")
    bars = fig.get("bars")
    if bars is not None:
        cats, series = (bars.get("categories"), bars.get("series")) if isinstance(bars, dict) else (None, None)
        if not isinstance(cats, list) or not cats or not isinstance(series, list) or not series:
            errors.append("bars need categories and series")
        else:
            if len(series) > 4:
                errors.append("at most four series of bars can be told apart")
            if len(cats) * len(series) > 24:
                errors.append("too many bars to read at phone width (at most 24)")
            for s in series:
                values = s.get("values") if isinstance(s, dict) else None
                if not isinstance(values, list) or len(values) != len(cats) or not all(_is_num(v) for v in values):
                    errors.append("each bar series needs one number for each category")
                elif any(v < lo_y or v > hi_y for v in values):
                    errors.append("a bar is outside the vertical axis")
                if len(series) > 1 and isinstance(s, dict) and not str(s.get("label", "")).strip():
                    errors.append("grouped bars need a label on every series")
    d = fig.get("dots")
    if d is not None:
        values = d.get("values") if isinstance(d, dict) else None
        if not isinstance(values, list) or not values or not all(_is_point(v) for v in values):
            errors.append("dots need values as [value, count] pairs")
        else:
            for v, n in values:
                if not lo_x <= v <= hi_x:
                    errors.append(f"dot plot value {v} is outside the axis")
                if n != int(n) or n < 1 or n > 12:
                    errors.append(f"dot plot count {n} must be a whole number from 1 to 12")
    boxes = fig.get("boxes")
    if boxes is not None:
        if not isinstance(boxes, list) or not boxes or len(boxes) > 4:
            errors.append("boxes need one to four box plots")
        else:
            for b in boxes:
                five = [b.get(k) for k in ("min", "q1", "median", "q3", "max")] if isinstance(b, dict) else [None]
                if not all(_is_num(v) for v in five):
                    errors.append("a box plot needs min, q1, median, q3 and max")
                    continue
                if any(y < x for x, y in zip(five, five[1:])):
                    errors.append(f"box plot {b.get('label', '')!r}: the five numbers must not decrease")
                for v in five + list(b.get("outliers", [])):
                    if not _is_num(v) or not lo_x <= v <= hi_x:
                        errors.append(f"box plot {b.get('label', '')!r} has a value outside the axis: {v!r}")
                if len(boxes) > 1 and not str(b.get("label", "")).strip():
                    errors.append("several box plots need a label each")
    return errors


def _validate_diagram(fig):
    errors = []
    w, h = fig.get("width"), fig.get("height")
    if not (_is_num(w) and _is_num(h)) or w <= 0 or h <= 0:
        return ["diagram needs a positive width and height"]
    if h / w > 1.6:
        errors.append("diagram is more than 1.6 times as tall as it is wide; it will not fit on a phone screen")
    elements = fig.get("elements")
    if not isinstance(elements, list) or not elements:
        return errors + ["diagram needs a list of elements"]
    slack = 2.0

    def on_canvas(p):
        return -slack <= p[0] <= w + slack and -slack <= p[1] <= h + slack

    for i, e in enumerate(elements):
        kind = e.get("type") if isinstance(e, dict) else None
        where = f"element {i + 1} ({kind})"
        if kind not in _ELEMENTS:
            errors.append(f"element {i + 1} has an unknown type {kind!r}")
            continue
        nums, pts, lists = _ELEMENTS[kind]
        bad = [k for k in nums if not _is_num(e.get(k))] + [k for k in pts if not _is_point(e.get(k))]
        for k in lists:
            v = e.get(k)
            if not isinstance(v, list) or not v or not all(_is_point(p) for p in v):
                bad.append(k)
        if bad:
            errors.append(f"{where} is missing or has a malformed {_join(bad)}")
            continue
        for key in ("fill", "stroke", "color"):
            if e.get(key) is not None and e[key] not in PALETTE + ("none",):
                errors.append(f"{where}: {key} {e[key]!r} is not a palette name ({', '.join(PALETTE)}, none)")
        if e.get("size") is not None and kind not in ("male", "female") and e["size"] not in ("xs", "s", "m", "l"):
            errors.append(f"{where}: size {e['size']!r} is not xs, s, m or l")
        corners = []
        if kind == "rect":
            corners = [(e["x"], e["y"]), (e["x"] + e["w"], e["y"] + e["h"])]
            if e["w"] <= 0 or e["h"] <= 0:
                errors.append(f"{where} needs a positive w and h")
        elif kind in ("circle", "arc", "wedge"):
            r = e["r"]
            if r <= 0:
                errors.append(f"{where} needs a positive r")
            corners = [(e["cx"] - r, e["cy"] - r), (e["cx"] + r, e["cy"] + r)] if kind == "circle" else [(e["cx"], e["cy"])]
        elif kind == "ellipse":
            corners = [(e["cx"] - e["rx"], e["cy"] - e["ry"]), (e["cx"] + e["rx"], e["cy"] + e["ry"])]
        elif kind in ("text", "male", "female"):
            corners = [(e["x"], e["y"])]
            if kind == "text" and not str(e.get("text", "")).strip():
                errors.append(f"{where} has no text")
            if kind == "text" and e.get("anchor") not in (None, "start", "middle", "end"):
                errors.append(f"{where}: anchor {e['anchor']!r} is not start, middle or end")
        elif kind == "band":
            corners = [(e.get("x", 0), e["y"]), (e.get("x", 0), e["y"] + e["h"])]
        elif kind == "force":
            corners = [tuple(e["from"])]
            if "to" in e:
                if not _is_point(e["to"]):
                    errors.append(f"{where} has a malformed to")
                else:
                    corners.append(tuple(e["to"]))
            elif not (_is_num(e.get("angle")) and _is_num(e.get("length")) and e["length"] > 0):
                errors.append(f"{where} needs a to point, or an angle and a positive length")
            else:
                a = math.radians(e["angle"])
                corners.append((e["from"][0] + math.cos(a) * e["length"], e["from"][1] - math.sin(a) * e["length"]))
        else:
            corners = [tuple(e[k]) for k in pts] + [tuple(p) for k in lists for p in e[k]]
            for p in e.get("via") or []:
                if not _is_point(p):
                    errors.append(f"{where} has a malformed via point")
                else:
                    corners.append(tuple(p))
        if kind in _PART_MAKERS and math.hypot(e["to"][0] - e["from"][0], e["to"][1] - e["from"][1]) < 30:
            errors.append(f"{where} is drawn on a wire shorter than 30 units; the symbol will not fit")
        if kind == "arrow" and e.get("heads") not in (None, "end", "start", "both", "none"):
            errors.append(f"{where}: heads {e['heads']!r} is not end, start, both or none")
        off = [p for p in corners if not on_canvas(p)]
        if off:
            errors.append(f"{where} reaches outside the canvas at ({_g(off[0][0])}, {_g(off[0][1])})")
    return errors
