#!/usr/bin/env python3
"""Add a picture source: download it, crop and scale it, save it as WebP and write its ledger entry.

    python3 tools/dev/add_image.py https://www.loc.gov/item/2011661842/ apush-out-of-a-job --title "Out of a job once more!"
    python3 tools/dev/add_image.py https://commons.wikimedia.org/wiki/File:NAME.jpg apeuro-NAME --crop 2,2,98,96
    python3 tools/dev/add_image.py https://host/picture.jpg apworld-NAME --title ... --creator ... --date ... \\
            --rights "the holder's own words" --rights-url https://host/the-page-that-says-so

(needs Pillow; the generators, the validator and the app do not.)

The id is "<exam>-<slug>". The file goes to assets/images/sources/<id>.webp, at most 900 px wide and 90 KB, and
the entry to content/images/<exam>.json; running it again for the same id replaces both. ``--preview DIR`` also
writes the picture as a phone 360 points wide shows it: look at that one, and choose another picture if its words
cannot be read and are too many to transcribe.

Title, maker, date and the rights statement come from the record of the Library of Congress or of Wikimedia
Commons; the options override them. The script stops when the record does not say that the picture is free of
known restrictions or in the public domain, and when it is not dated before 1931, unless ``--us-government`` says
that the government of the United States made it. That is a check of the record, not legal advice: read the page.
Then write the ``alt`` text and the credit line with ``history_sets.image``.
"""
from __future__ import annotations

import argparse
import datetime
import html
import io
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from content_gen import source_images as S  # noqa: E402

AGENT = "Mozilla/5.0 (compatible; research)"
FREE = re.compile(r"no known (copyright )?restrictions|public domain|cc0|no known copyright|unaware of any copyright or other restrictions|free to use and reuse", re.I)
LAST_YEAR = 1930                                             # published in 1930 or before: public domain in the United States in 2026


def fetch(url, tries=5):
    """The body of an address. A busy or rate-limited server is asked again, more slowly each time."""
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or n == tries - 1:
                raise
        time.sleep(4 * 2 ** n)


def from_loc(url, get=fetch):
    """A Library of Congress item: its largest JPEG up to about 1,000 pixels, and what its record says."""
    number = re.search(r"/item/([\w.-]+)", url)[1]
    doc = json.loads(get(f"https://www.loc.gov/item/{number}/?fo=json"))
    item = doc["item"]
    files = [f for r in doc.get("resources", []) for group in r.get("files", []) for f in group if f.get("mimetype") == "image/jpeg"]
    if not files:
        raise SystemExit("this item has no JPEG; give the address of the file and the record by hand")
    best = max(files, key=lambda f: f.get("width") or 0)
    rights = item.get("rights_information") or item.get("rights_advisory") or ""
    names = [re.sub(r",? (artist|photographer|engraver|lithographer|author|cartographer)\.?$", "", n) for n in item.get("contributor_names") or []]
    return {"image": best["url"], "title": re.sub(r"\s*/.*$", "", item.get("title", "")).rstrip(". "), "creator": "; ".join(names),
            "date": str((item.get("item") or {}).get("date") or item.get("date") or "").rstrip(". "),
            "source_url": f"https://www.loc.gov/item/{number}/", "rights": rights if isinstance(rights, str) else " ".join(rights),
            "rights_url": f"https://www.loc.gov/item/{number}/"}


def _plain(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<(style|script).*?</\1>|<[^>]+>", " ", markup))).strip()


def from_commons(url, get=fetch):
    """A Wikimedia Commons file page: the file, and what the page says about it."""
    name = urllib.parse.unquote(url.split("/wiki/File:", 1)[1]).replace(" ", "_")
    page = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(name)
    text = get(page).decode("utf-8", "replace").replace("&#95;", "_")
    full = re.search(r'class="fullImageLink".*?href="(https://upload\.wikimedia\.org/[^"?]+)', text, re.S)
    if not full:
        raise SystemExit("no file link on the page")

    # Wikimedia asks scripts for one of the sizes it lists, not for the original, which can be hundreds of megabytes
    listed = re.findall(r'"https://\w+\.wikimedia\.org(/wikipedia/commons/thumb/[^"?]+?/(\d+)px-[^"?]+)', text)
    mine = full[1].split("/commons/", 1)[1]
    sizes = sorted((int(w), path) for path, w in listed if f"/thumb/{mine}/" in path and 900 <= int(w) <= 1280)

    def cell(kind):
        m = re.search(rf'id="fileinfotpl_{kind}".*?</t[dh]>\s*<td[^>]*>(.*?)</td>', text, re.S)
        return _plain(m[1]) if m else ""
    said = [_plain(m) for m in re.findall(r'(?s)<span class="licensetpl_(?:short|long|usageterms)"[^>]*>(.*?)</span>', text)]
    title = cell("art_title") or cell("desc")
    return {"image": html.unescape("https://upload.wikimedia.org" + sizes[0][1] if sizes else full[1]), "title": title if len(title) < 120 else name.rsplit(".", 1)[0].replace("_", " "),
            "creator": cell("aut"), "date": re.sub(r"\s*date QS:.*", "", cell("date")), "source_url": page, "rights": "; ".join(dict.fromkeys(filter(None, said))), "rights_url": page}


def prepare(data, crop=None, width=S.MAX_WIDTH, limit=S.MAX_BYTES):
    """The picture as WebP bytes, its size, and the picture itself. ``crop`` is (left, top, right, bottom) in percent."""
    from PIL import Image, ImageChops, ImageOps, ImageStat
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    if im.mode in ("RGBA", "LA", "P"):                       # a transparent margin becomes white paper
        im = im.convert("RGBA")
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im)
    im = im.convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop(tuple(round(v / 100 * n) for v, n in zip(crop, (w, h, w, h))))
    r, g, b = im.split()
    if max(ImageStat.Stat(ImageChops.difference(x, y)).mean[0] for x, y in ((r, g), (g, b), (r, b))) < 3:
        im = im.convert("L")                                 # a gray scan stays gray, without a cast from the scanner
    while True:
        w = min(width, im.width)
        out = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        for quality in range(84, 43, -8):
            buffer = io.BytesIO()
            out.save(buffer, "WEBP", quality=quality, method=6)
            if buffer.tell() <= limit:
                return buffer.getvalue(), out.size, out
        width = int(w * 0.88)
        if width < 480:
            raise SystemExit("the picture is too detailed for the size limit; choose a simpler one or crop to a part that stands alone")


def record(found, args):
    entry = {"id": args.id, "title": args.title or found["title"], "creator": args.creator or found["creator"],
             "date": args.date or found["date"], "source_url": args.source_url or found["source_url"],
             "rights": args.rights or found["rights"], "rights_url": args.rights_url or found["rights_url"],
             "checked": datetime.date.today().isoformat()}
    if missing := [k for k, v in entry.items() if not str(v).strip()]:
        raise SystemExit(f"the record has no {', '.join(missing)}: give it as an option")
    if not (FREE.search(entry["rights"]) or args.us_government):
        raise SystemExit(f"the holder does not mark this as free to use. It says: {entry['rights']!r}")
    years = [int(y) for y in re.findall(r"\b1\d{3}\b|\b20\d\d\b", entry["date"])]
    if not args.us_government and (not years or max(years) > LAST_YEAR):
        raise SystemExit(f"dated {entry['date']!r}: not shown to be published before {LAST_YEAR + 1}, and --us-government was not given")
    return entry


def save(entry, webp, size, root=S.ROOT):
    exam = entry["id"].split("-", 1)[0]
    folder, ledger = Path(root) / S.FOLDER, Path(root) / S.LEDGERS / f"{exam}.json"
    folder.mkdir(parents=True, exist_ok=True)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    (folder / f"{entry['id']}.webp").write_bytes(webp)
    entry = {**entry, "width": size[0], "height": size[1]}
    entries = [e for e in S.load_ledger(exam, root) if e["id"] != entry["id"]] + [entry]
    ledger.write_text(json.dumps(sorted(entries, key=lambda e: e["id"]), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return ledger


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("id")
    for name in ("title", "creator", "date", "rights", "rights-url", "source-url"):
        ap.add_argument(f"--{name}", default="")
    ap.add_argument("--crop", help="left,top,right,bottom in percent of the picture, e.g. 2,3,98,97; margins only, never content")
    ap.add_argument("--width", type=int, default=S.MAX_WIDTH)
    ap.add_argument("--us-government", action="store_true", help="a work of the United States government (any year)")
    ap.add_argument("--root", type=Path, default=S.ROOT, help="write into another folder, to try it out")
    ap.add_argument("--preview", type=Path, help="also write <id>-360.png here")
    args = ap.parse_args(argv)
    if not S.SLUG.match(args.id):
        ap.error("the id is <exam>-<slug>, in small letters, digits and hyphens")
    crop = [float(v) for v in args.crop.split(",")] if args.crop else None
    if crop and not (len(crop) == 4 and 0 <= crop[0] < crop[2] <= 100 and 0 <= crop[1] < crop[3] <= 100):
        ap.error("--crop needs left,top,right,bottom in percent")
    host = urllib.parse.urlparse(args.url).netloc
    if host.endswith("loc.gov") and "/item/" in args.url:
        found = from_loc(args.url)
    elif host == "commons.wikimedia.org" and "/wiki/File:" in args.url:
        found = from_commons(args.url)
    else:
        found = {"image": args.url, "title": "", "creator": "", "date": "", "source_url": args.url, "rights": "", "rights_url": ""}
    entry = record(found, args)
    webp, size, picture = prepare(fetch(found["image"]), crop, min(args.width, S.MAX_WIDTH))
    ledger = save(entry, webp, size, args.root)
    print(json.dumps({**entry, "width": size[0], "height": size[1]}, indent=2, ensure_ascii=False))
    print(f"{S.FOLDER}/{args.id}.webp: {size[0]} x {size[1]} px, {len(webp) / 1024:.0f} KB; entry in {ledger}")
    if args.preview:
        args.preview.mkdir(parents=True, exist_ok=True)
        picture.resize((320, round(320 * size[1] / size[0]))).save(args.preview / f"{args.id}-360.png")
    print("Next: read the holder's page, look at the picture at phone size, and write its alt text and credit line.")


if __name__ == "__main__":
    main()
