"""Pictures used as sources in the AP history courses: cartoons, posters, photographs, old maps.

A picture is an ``image`` stimulus (build one with ``history_sets.image``):

    {"type": "image", "title": "...", "image": {"id": "<exam>-<slug>", "alt": "...", "credit": "..."}}

Its file is ``assets/images/sources/<id>.webp``; where it comes from, who made it and what its holder
says about rights is one entry of the ledger ``content/images/<exam>.json``. The app reads the ledger for
its "Sources and credits" screen. ``tools/dev/add_image.py`` downloads a picture and writes both.

``problems`` is what ``tools/validate_content.py`` runs. It needs no image library: the size of a WebP
file is read from its header.
"""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
FOLDER = "assets/images/sources"
LEDGERS = "content/images"
MAX_WIDTH, MAX_BYTES = 900, 90 * 1024
MIN_WIDTH = 320                                              # narrower than the screen, a picture is drawn blurred
MIN_ALT_WORDS = 25
FIELDS = ("id", "title", "creator", "date", "source_url", "rights", "rights_url", "checked", "width", "height")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)+$")
# a description that starts like this is about the file, not about what is seen in it
EMPTY_START = re.compile(r"^(an? )?(image|picture|photo) (of|shows|showing)\b", re.I)


def webp_size(data):
    """(width, height) from the first bytes of a WebP file; ValueError when it is not one."""
    if len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("not a WebP file")
    kind = data[12:16]
    if kind == b"VP8X":
        return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
    if kind == b"VP8 ":
        return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    raise ValueError(f"unknown WebP chunk {kind!r}")


def load_ledger(exam_id, root=ROOT):
    path = Path(root) / LEDGERS / f"{exam_id}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def pieces(stimulus):
    """A stimulus, or the parts of a set of them."""
    if not isinstance(stimulus, dict):
        return []
    return [p for part in stimulus.get("parts") or [] for p in pieces(part)] if stimulus.get("type") == "set" else [stimulus]


def in_question(q):
    return [p for p in pieces(q.get("stimulus")) if p.get("type") == "image"]


def in_task(task):
    """The pictures of a free-response task, in its sources and beside its model answers."""
    shown = [task.get("stimulus")] + [part.get("answer_stimulus") for part in task.get("parts") or []]
    return [p for s in shown for p in pieces(s) if p.get("type") == "image"]


def stimulus_problems(part):
    """What is wrong with one ``image`` stimulus, whatever the state of the files."""
    image = part.get("image")
    if not isinstance(image, dict):
        return ["an image stimulus needs an image object"]
    out = []
    if extra := set(image) - {"id", "alt", "credit"}:
        out.append(f"unknown keys {sorted(extra)}")
    for key in ("id", "alt", "credit"):
        if not str(image.get(key) or "").strip():
            out.append(f"no {key}")
    if not str(part.get("title") or "").strip():
        out.append("no title")
    alt = str(image.get("alt") or "")
    if 0 < len(alt.split()) < MIN_ALT_WORDS:
        out.append(f"the alt text has {len(alt.split())} words; it must describe the picture fully enough to answer the "
                   f"questions without seeing it (at least {MIN_ALT_WORDS})")
    if EMPTY_START.match(alt):
        out.append("the alt text starts with a word for the file; start with what is seen")
    return out


def _entry_problems(entry, exam_id, root):
    if not isinstance(entry, dict):
        return ["an entry is not an object"]
    pid = entry.get("id") or "?"
    out = [f"{pid}: ledger entry has no {key}" for key in FIELDS if not str(entry.get(key) or "").strip()]
    if extra := set(entry) - set(FIELDS):
        out.append(f"{pid}: ledger entry has unknown keys {sorted(extra)}")
    if not (SLUG.match(str(pid)) and str(pid).startswith(exam_id + "-")):
        out.append(f"{pid}: the id must be {exam_id}-<slug> in small letters, digits and hyphens")
    for key in ("source_url", "rights_url"):
        if entry.get(key) and not str(entry[key]).startswith("https://"):
            out.append(f"{pid}: {key} is not an https address")
    if entry.get("checked"):
        try:
            datetime.date.fromisoformat(str(entry["checked"]))
        except ValueError:
            out.append(f"{pid}: checked is not a date (YYYY-MM-DD)")
    if entry.get("rights") and len(str(entry["rights"]).split()) < 2:
        out.append(f"{pid}: rights must quote what the holder says about them")
    path = Path(root) / FOLDER / f"{pid}.webp"
    if not path.exists():
        return out + [f"{pid}: no file {FOLDER}/{pid}.webp"]
    data = path.read_bytes()
    try:
        size = webp_size(data)
    except ValueError as e:
        return out + [f"{pid}: {path.name}: {e}"]
    if len(data) > MAX_BYTES:
        out.append(f"{pid}: the file is {len(data) / 1024:.0f} KB; the limit is {MAX_BYTES // 1024} KB")
    if not MIN_WIDTH <= size[0] <= MAX_WIDTH:
        out.append(f"{pid}: the picture is {size[0]} px wide; it must be {MIN_WIDTH} to {MAX_WIDTH}")
    if size[1] > 2 * size[0]:
        out.append(f"{pid}: the picture is {size[0]} x {size[1]} px, more than twice as tall as it is wide; a question under it is off the screen")
    if size != (entry.get("width"), entry.get("height")):
        out.append(f"{pid}: the ledger says {entry.get('width')} x {entry.get('height')} px, the file is {size[0]} x {size[1]}")
    return out


def problems(exam_id, shown, root=ROOT):
    """Everything wrong with an exam's pictures. ``shown`` is a list of (where, image stimulus)."""
    out = []
    ledger = load_ledger(exam_id, root)
    ids = [e.get("id") for e in ledger if isinstance(e, dict)]
    out += [f"{i}: two ledger entries" for i in sorted({i for i in ids if ids.count(i) > 1})]
    for entry in ledger:
        out += _entry_problems(entry, exam_id, root)
    used, said = set(), set()
    for where, part in shown:
        pid = (part.get("image") or {}).get("id")
        used.add(pid)
        key = json.dumps(part, sort_keys=True)
        if key in said:                                       # three questions share a source: say what is wrong with it once
            continue
        said.add(key)
        out += [f"{where}: image: {e}" for e in stimulus_problems(part)]
        if pid and pid not in ids:
            out.append(f"{where}: image {pid!r} is not in {LEDGERS}/{exam_id}.json")
    out += [f"{i}: in the ledger, but no question shows it" for i in ids if i not in used]
    return out


def orphans(root=ROOT):
    """Picture files that no ledger names: they would be bundled with no record of their rights."""
    known = {e.get("id") for p in sorted((Path(root) / LEDGERS).glob("*.json")) for e in json.loads(p.read_text(encoding="utf-8"))}
    return [p.name for p in sorted((Path(root) / FOLDER).glob("*")) if not p.name.startswith(".") and p.stem not in known]
