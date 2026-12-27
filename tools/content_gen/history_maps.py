"""Maps of the past for the AP history sets, drawn by the app from outlines of the states of that time.

    from . import history_maps as M
    figure(M.europe_1815(letters={"A": "Prussia", "B": "Russia"}))
    figure(M.africa_1914(shade={"France": 1, "Britain": 2}, key={1: "French", 2: "British"}))

One function for each map; ``places(map)`` lists the names it takes. Every function has the same options:

``letters``   {"A": place, ...}: a letter on each place, in the place of its name.
``shade``     {state: 1 or 2} (or a list of states, all 2): 1 is striped, 2 is solid. Needs ``key``.
``key``       {1: words, 2: words, 0: words}: what the shading means (0 is unshaded, left out if not given).
              In a prompt call them "striped", "solid" and "unshaded", never dark or light.
``names``     True: the usual names, without the states that carry a letter; False: none; or a list of the states to name.
``caption``   the line above the map; the map's own title unless given.
``note``      a sentence added to the description, for something the question needs.

The description for screen readers (``alt``) is written here. It gives the name of a state only when the map
prints it; a lettered or unnamed state is described by where it lies, so that the description does not answer a
question the map leaves open. Read it with your question all the same.

The outlines are in data/history_outlines.json, made by tools/make_history_outlines.py from Cliopatria (CC BY
4.0) and Natural Earth. What was checked, against what, and what each map cannot show is in
docs/fact-checks/v320-images.md: do not ask about a border that file says is approximate.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from . import figures as F

_DATA = json.loads((Path(__file__).parent / "data" / "history_outlines.json").read_text(encoding="utf-8"))
SOURCE = _DATA["source"]
MAPS = _DATA["maps"]
_LEVEL = [{"fill": "surface"}, {"fill": "accent", "hatch": True}, {"fill": "accent", "solid": True}]
_SHADING = ["Unshaded", "Striped", "Solid"]                 # words that hold in both themes, unlike "darker"


class _Map:
    """What a map's outlines do not say: how each place is described.

    ``where``: {place: where it lies}; ``owner``: {place: state} for places that are parts of a state; ``about``:
    the last sentences of the description; ``quiet``: outlines that are only background. The data's ``labels`` are
    {state: [words, x, y]}, with a fourth item for a name that stands beside its state and not on it."""

    def __init__(self, name, where, owner=None, about="", quiet=()):
        self.name, self.where, self.owner, self.about, self.quiet = name, where, owner or {}, about, set(quiet)
        self.data = MAPS[name]
        self.labels = self.data["labels"]
        self.states = [u for u in self.data["units"] if u not in self.quiet]
        self.places = list(self.data["spots"])
        assert set(self.places) <= set(where), sorted(set(self.places) - set(where))
        assert set(self.labels) <= set(self.states), sorted(set(self.labels) - set(self.states))

    def state(self, place):
        return self.owner.get(place, place)

    def draw(self, letters=None, shade=None, key=None, names=True, caption=None, note=""):
        letters, d = dict(letters or {}), self.data
        shade = shade if isinstance(shade, dict) else {u: 2 for u in shade or ()}
        for what, given, known in (("letters", letters.values(), self.places), ("shade", shade, self.states)):
            if unknown := set(given) - set(known):
                raise ValueError(f"{self.name}: {what} names {sorted(unknown)}; it can name {known}")
        if len(set(letters.values())) != len(letters):
            raise ValueError(f"{self.name}: two letters on one place")
        key = dict(key or {})
        if bool(shade) != bool(key) or {v for v in shade.values()} - set(key):
            raise ValueError(f"{self.name}: every shading needs an entry in the key")
        lettered = {self.state(p) for p in letters.values()}         # a printed name would tell what the letter asks
        printed = [u for u in self.labels if u not in lettered] if names is True else [u for u in self.labels if names and u in names]
        if names not in (True, False) and (unknown := set(names) - set(self.labels)):
            raise ValueError(f"{self.name}: no name can be printed for {sorted(unknown)}; there is room for {list(self.labels)}")
        lift, els = 3.0, [F.rect(0, 3, F.W, d["height"], fill="muted", stroke="none")]          # the sea, set off from unshaded land
        order = [u for u in d["units"] if u in self.quiet] + [u for u in d["units"] if u not in self.quiet]
        for u in order:
            for ring in d["units"][u]:
                els.append(F.polygon([(x, round(y + lift, 1)) for x, y in ring], stroke="muted" if u in self.quiet else "ink",
                                     line_width=0.5 if u in self.quiet else 0.8, **_LEVEL[shade.get(u, 0)]))
        on = lambda place: "surface" if shade.get(self.state(place)) == 2 else None        # words on the strong shading
        clear = lambda x, y: all(math.hypot(x - d["spots"][p][0], y - d["spots"][p][1]) > 18 for p in letters.values())
        for u in printed:
            words, x, y, *beside = self.labels[u]
            for words, x, y in [(words, x, y)] + d["again"].get(u, []):       # "again": the name on the other parts of a divided state
                if clear(x, y):
                    els.append(F.text(x, y + lift, words, size="xs", weight="normal", color=None if beside else on(u)))
        for letter, place in letters.items():
            x, y = d["spots"][place]
            els.append(F.text(x, round(y + lift, 1), letter, size="l", color=on(place)))
        y = d["height"] + lift + 8
        if key:
            x, y = 6.0, round(y + 6, 1)
            for level in sorted(key, reverse=True):
                wide = 21 + F.text_width(key[level], 10.5, False)
                if x > 6 and x + wide > F.W - 4:
                    x, y = 6.0, y + 16
                els += [F.rect(x, y - 6, 16, 11, stroke="ink", line_width=1, **_LEVEL[level]),
                        F.text(x + 21, y, key[level], anchor="start", size="s", weight="normal")]
                x = round(x + wide + 14, 1)
            y += 10
        said = []
        for letter, place in letters.items():
            level = f" ({_SHADING[shade.get(self.state(place), 0)].lower()})" if shade else ""
            said.append(f"{letter} is on {self.where[place]}{level}.")

        def say(u):
            marks = [l for l, p in letters.items() if self.state(p) == u]
            return u if u in printed else f"the state marked {F._join(marks)}" if marks and u not in self.owner.values() else self.where.get(u, u)
        for level in sorted(key, reverse=True):
            group = [say(u) for u in self.states if shade.get(u, 0) == level]
            if level or 0 in key:
                said.append(f"{_SHADING[level]} ({key[level]}): {'; '.join(group)}.")
        if printed:
            said.append(f"{'Names' if letters or key else 'States named'} on the map: {', '.join(self.labels[u][0].replace(chr(10), ' ').replace('- ', '-') for u in printed)}.")
        title = d["title"]
        said.append(f"The map shows {title[0].lower() + title[1:] if title.startswith('The ') else title}, each state in outline.")
        said += [s for s in (self.about, note) if s]
        return F.diagram(els, alt=" ".join(said), height=round(y, 1), caption=caption or title)


# --------------------------------------------------------------------------- Europe in 1815

_E1815 = _Map("europe_1815", where={
    "United Kingdom": "the island state west of the North Sea, with the smaller island beside it",
    "France": "the large state between the Atlantic, the Pyrenees, the Alps and the Rhine",
    "Spain": "the state that fills most of the peninsula south of the Pyrenees",
    "Portugal": "the state on the Atlantic edge of the southwestern peninsula",
    "Netherlands": "the small state on the North Sea coast between France and the German lands",
    "Denmark": "the small state on the peninsula and islands between the North Sea and the Baltic",
    "Sweden-Norway": "the state that fills the whole Scandinavian peninsula",
    "Russia": "the very large state in the east, from the Arctic to the Black Sea, reaching west into central Poland",
    "Prussia": "a state in two separate parts, a long one on the south coast of the Baltic and a smaller one on the Rhine in the west",
    "Austria": "the large state in the middle of the continent, from the Alps and northern Italy east past the Carpathians",
    "Smaller German states": "the group of small states in the middle of the continent, between the two parts of a larger state and south to the Alps",
    "Switzerland": "the small landlocked state in the Alps, east of France",
    "Sardinia": "the state in the northwest corner of the Italian peninsula, with a large island",
    "Italian duchies": "the small states in the north and center of the Italian peninsula, on its western side",
    "Papal States": "the state across the middle of the Italian peninsula",
    "Two Sicilies": "the state in the south of the Italian peninsula, with the island at its tip",
    "Ottoman Empire": "the state in the southeast, on both sides of the straits between the Aegean and the Black Sea",
})


def europe_1815(**options):
    """Europe after the Congress of Vienna."""
    return _E1815.draw(**options)


# --------------------------------------------------------------------------- Africa in 1914

_A1914 = _Map("africa_1914", owner={
    **dict.fromkeys(("French West Africa", "Algeria", "Morocco", "French Equatorial Africa", "Madagascar"), "France"),
    **dict.fromkeys(("Egypt", "Sudan", "Nigeria", "British East Africa", "Gold Coast", "Rhodesia", "Union of South Africa"), "Britain"),
    **dict.fromkeys(("Cameroon", "German East Africa", "German South West Africa"), "Germany"),
    **dict.fromkeys(("Angola", "Mozambique"), "Portugal"), **dict.fromkeys(("Libya", "Italian Somaliland"), "Italy"),
    "Belgian Congo": "Belgium", "Spanish Sahara": "Spain"}, where={
    "French West Africa": "the interior of West Africa, the southwestern Sahara and the lands south of it",
    "Algeria": "the middle of the Mediterranean coast of northwest Africa and the desert behind it",
    "Morocco": "the northwest corner of Africa, facing the Atlantic",
    "French Equatorial Africa": "the land south of the central Sahara, west of the upper Nile and north of the Congo basin",
    "Madagascar": "the large island off the southeast coast",
    "Egypt": "the northeast corner of Africa, around the lower Nile",
    "Sudan": "the lands along the upper Nile, south of the northeast corner of Africa",
    "Nigeria": "the coast of the Gulf of Guinea around the lower Niger River",
    "British East Africa": "the East African coast at the equator and the highlands behind it",
    "Gold Coast": "a small territory on the West African coast, east of the Ivory Coast",
    "Rhodesia": "the inland plateau north and south of the Zambezi River",
    "Union of South Africa": "the southern tip of the continent",
    "Cameroon": "the coast at the inner corner of the Gulf of Guinea and the land behind it",
    "German East Africa": "the East African coast south of the equator, east of the great lakes",
    "German South West Africa": "the dry Atlantic coast in the southwest, north of the southern tip",
    "Angola": "the Atlantic coast south of the mouth of the Congo River",
    "Mozambique": "the southeast coast, opposite the large island",
    "Belgian Congo": "the great basin in the middle of the continent, with a narrow outlet to the Atlantic",
    "Libya": "the middle of the Mediterranean coast, west of the northeast corner of Africa, and the desert behind it",
    "Italian Somaliland": "the Indian Ocean coast of the Horn of Africa",
    "Spanish Sahara": "the desert coast of the Atlantic in the northwest",
    "Ethiopia": "the highlands of the Horn of Africa, with no coast",
    "Liberia": "a small territory on the bend of the West African coast",
})


def africa_1914(**options):
    """Africa on the eve of the First World War, by the power that ruled each part. States for ``shade`` and
    ``names`` are the powers, Ethiopia and Liberia; places for ``letters`` are territories."""
    return _A1914.draw(**options)


# --------------------------------------------------------------------------- the khanates

_K1300 = _Map("khanates_1300", quiet=["Other lands"], where={
    "Yuan dynasty": "the easternmost and largest realm, from Mongolia and Tibet across China to the Pacific",
    "Golden Horde": "the northwestern realm, on the steppe north of the Black Sea, the Caspian Sea and the Aral Sea",
    "Ilkhanate": "the southwestern realm, from Anatolia and Mesopotamia across Persia",
    "Chagatai Khanate": "the realm in the middle, in Central Asia, with no coast",
}, about="Korea, a vassal kingdom, is drawn with the easternmost realm.")


def khanates_1300(**options):
    """The four realms into which the Mongol Empire divided, about 1300."""
    return _K1300.draw(**options)


_BY_NAME = {m.name: m for m in list(globals().values()) if isinstance(m, _Map)}


def places(draw):
    """The names a map takes: (places for ``letters``, states for ``shade`` and ``names``)."""
    m = _BY_NAME[draw.__name__]
    return m.places, m.states
