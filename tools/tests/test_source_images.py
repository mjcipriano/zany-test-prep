"""Pictures used as sources (source_images.py, tools/dev/add_image.py): the files, the ledger of rights, the descriptions.

Run from the repo root:  python3 -m unittest tools.tests.test_source_images
"""
from __future__ import annotations

import json
import sys
import tempfile
import types
import unittest
from pathlib import Path

from jsonschema import Draft7Validator

from tools.tests import helpers
from content_gen import history_sets, source_images as S

sys.path.insert(0, str(helpers.ROOT / "tools" / "dev"))
import add_image  # noqa: E402

ALT = ("A man in a tall hat stands on a hill and points at a train that crosses a wooden bridge below him. Smoke rises "
       "from the engine. The words THE NEW ROAD are painted on the bridge.")
ENTRY = {"id": "apush-new-road", "title": "The New Road", "creator": "A. Maker", "date": "1880", "source_url": "https://www.loc.gov/item/1/",
         "rights": "No known restrictions on publication.", "rights_url": "https://www.loc.gov/item/1/", "checked": "2026-12-27",
         "width": 600, "height": 400}


def webp(w, h, size=300):
    """The header of a WebP file (lossy) of a given size in pixels and in bytes."""
    body = b"RIFF" + (size - 8).to_bytes(4, "little") + b"WEBPVP8 " + (size - 20).to_bytes(4, "little") + b"\x30\x01\x00\x9d\x01\x2a"
    return (body + w.to_bytes(2, "little") + h.to_bytes(2, "little")).ljust(size, b"\0")


def shown(pid="apush-new-road", alt=ALT, credit="A. Maker, The New Road, 1880", title="The New Road"):
    return history_sets.image(pid, title, alt, credit)


class SourceImageTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def put(self, entries, files):
        (self.root / S.LEDGERS).mkdir(parents=True, exist_ok=True)
        (self.root / S.FOLDER).mkdir(parents=True, exist_ok=True)
        (self.root / S.LEDGERS / "apush.json").write_text(json.dumps(entries))
        for name, data in files.items():
            (self.root / S.FOLDER / name).write_bytes(data)

    def problems(self, entry=None, data=None, part=None):
        self.put([{**ENTRY, **(entry or {})}], {"apush-new-road.webp": data or webp(600, 400)})
        return S.problems("apush", [("question q1", part or shown())], self.root)

    def test_a_sound_picture_passes(self):
        self.assertEqual(self.problems(), [])

    def test_no_pictures_is_fine(self):
        self.assertEqual(S.problems("apush", [], self.root), [])
        self.assertEqual(S.orphans(self.root), [])

    def test_the_file(self):
        self.assertIn("limit is 90 KB", " ".join(self.problems(data=webp(600, 400, 95 * 1024))))
        self.assertIn("1000 px wide", " ".join(self.problems({"width": 1000}, webp(1000, 400))))
        self.assertIn("200 px wide", " ".join(self.problems({"width": 200}, webp(200, 300))))
        self.assertIn("twice as tall", " ".join(self.problems({"width": 400, "height": 900}, webp(400, 900))))
        self.assertIn("the file is 601 x 400", " ".join(self.problems(data=webp(601, 400))))
        self.assertIn("not a WebP file", " ".join(self.problems(data=b"\x89PNG" + b"\0" * 60)))
        self.put([ENTRY, {**ENTRY, "id": "apush-lost"}], {})
        self.assertIn("no file", " ".join(S.problems("apush", [("q", shown("apush-lost"))], self.root)))

    def test_the_ledger(self):
        for key in S.FIELDS:
            if key != "id":
                self.assertTrue(any(f"no {key}" in p for p in self.problems({key: ""})), key)
        self.assertIn("rights must quote", " ".join(self.problems({"rights": "yes"})))
        self.assertIn("not a date", " ".join(self.problems({"checked": "today"})))
        self.assertIn("not an https address", " ".join(self.problems({"source_url": "a book"})))
        self.assertIn("unknown keys", " ".join(self.problems({"note": "x"})))

    def test_every_picture_is_in_the_ledger_and_every_entry_is_used(self):
        self.put([ENTRY], {"apush-new-road.webp": webp(600, 400), "apush-stray.webp": webp(600, 400)})
        found = " ".join(S.problems("apush", [("question q1", shown("apush-other"))], self.root))
        self.assertIn("'apush-other' is not in content/images/apush.json", found)
        self.assertIn("apush-new-road: in the ledger, but no question shows it", found)
        self.assertEqual(S.orphans(self.root), ["apush-stray.webp"])

    def test_the_description(self):
        self.assertIn("alt text has 3 words", " ".join(self.problems(part=shown(alt="A man points."))))
        self.assertIn("start with what is seen", " ".join(self.problems(part=shown(alt="A picture of " + ALT))))
        self.assertIn("no credit", " ".join(self.problems(part=shown(credit=""))))
        self.assertIn("no title", " ".join(self.problems(part=shown(title=""))))

    def test_pictures_inside_sets_and_free_response_tasks_are_found(self):
        both = history_sets.several("Two", [history_sets.text("T", "Words.", "Someone, 1900"), shown()])
        self.assertEqual(S.in_question({"stimulus": both}), [shown()])
        self.assertEqual(S.in_question({}), [])
        self.assertEqual(S.in_task({"stimulus": both, "parts": [{"answer_stimulus": shown("apush-b")}, {}]}), [shown(), shown("apush-b")])

    def test_the_schema_takes_a_picture_alone_and_in_a_set(self):
        schema = json.loads((helpers.ROOT / "content" / "schemas" / "question.schema.json").read_text())
        check = Draft7Validator({"definitions": schema["definitions"], **schema["properties"]["stimulus"]})
        good = history_sets.several("Two", [history_sets.text("T", "Words.", "Someone, 1900"), shown()])
        self.assertEqual([e.message for s in (shown(), good) for e in check.iter_errors(s)], [])
        bad = shown()
        bad["image"].pop("alt")
        self.assertTrue(list(check.iter_errors(bad)))
        self.assertTrue(list(check.iter_errors({**good, "parts": [bad, bad]})))


class CreditsTests(unittest.TestCase):
    """content/credits.json: what the credits screen lists besides the pictures."""

    @classmethod
    def setUpClass(cls):
        cls.items = [i for g in json.loads((helpers.ROOT / "content" / "credits.json").read_text()) for i in g["items"]]

    def test_every_entry_is_complete(self):
        for i in self.items:
            self.assertLessEqual({"name", "use", "license", "license_url", "url"}, set(i), i["name"])
            self.assertTrue(i["license_url"].startswith("https://") and i["url"].startswith("https://"), i["name"])

    def test_the_maps(self):
        item = next(i for i in self.items if "Cliopatria" in i["name"])
        source = json.loads((helpers.ROOT / "tools/content_gen/data/history_outlines.json").read_text())["source"]
        for words in ("CC BY 4.0", "247"):
            self.assertIn(words, " ".join(item.values()))
            self.assertIn(words, source)
        self.assertIn("changed", item["use"])
        self.assertTrue(any(i["name"] == "Natural Earth" for i in self.items))

    def test_the_fonts(self):
        import yaml
        pubspec = yaml.safe_load((helpers.ROOT / "pubspec.yaml").read_text())
        said = {i["name"]: i for i in self.items}
        licenses = "".join(p.read_text() for p in (helpers.ROOT / "assets/fonts").glob("OFL*.txt"))
        for font in pubspec["flutter"]["fonts"]:
            self.assertIn(font["family"], said)
            self.assertIn(said[font["family"]]["by"], licenses)


class AddImageTests(unittest.TestCase):
    LOC = {"item": {"title": "The new road / A. Maker.", "contributor_names": ["Maker, A., 1840-1900, artist"], "date": "1880-01-01",
                    "item": {"date": "1880 January 1."}, "rights_information": "No known restrictions on publication."},
           "resources": [{"files": [[{"mimetype": "image/jpeg", "url": "small", "width": 150}, {"mimetype": "image/jpeg", "url": "big", "width": 1024},
                                     {"mimetype": "image/tiff", "url": "tif", "width": 0}]]}]}
    PAGE = ('<div class="fullImageLink" id="file"><a href="https://upload.wikimedia.org/wikipedia/commons/a/b/Road.jpg?utm=1"><img></a></div>'
            '<tr><td id="fileinfotpl&#95;desc" class="x">Description</td><td><div>The New Road</div></td></tr>'
            '<tr><td id="fileinfotpl&#95;date">Date</td><td><time>1880</time> date QS:P571</td></tr>'
            '<tr><td id="fileinfotpl&#95;aut">Author</td>\n<td><a>A. Maker</a></td></tr>'
            '<span class="licensetpl&#95;short" style="display:none;">Public domain</span>')

    @staticmethod
    def options(**given):
        blank = dict.fromkeys(("title", "creator", "date", "source_url", "rights", "rights_url"), "")
        return types.SimpleNamespace(**{"id": "apush-new-road", "us_government": False, **blank, **given})

    def test_library_of_congress_record(self):
        found = add_image.from_loc("https://www.loc.gov/item/2011661842/", get=lambda url: json.dumps(self.LOC))
        self.assertEqual((found["image"], found["title"], found["creator"], found["date"]), ("big", "The new road", "Maker, A., 1840-1900", "1880 January 1"))
        self.assertEqual(add_image.record(found, self.options())["rights"], "No known restrictions on publication.")

    def test_commons_page(self):
        found = add_image.from_commons("https://commons.wikimedia.org/wiki/File:Road.jpg", get=lambda url: self.PAGE.encode())
        self.assertEqual(found["image"], "https://upload.wikimedia.org/wikipedia/commons/a/b/Road.jpg")
        listed = self.PAGE + '<img srcset="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/b/Road.jpg/960px-Road.jpg?utm=1">'
        self.assertEqual(add_image.from_commons("https://commons.wikimedia.org/wiki/File:Road.jpg", get=lambda url: listed.encode())["image"],
                         "https://upload.wikimedia.org/wikipedia/commons/thumb/a/b/Road.jpg/960px-Road.jpg")
        self.assertEqual((found["title"], found["creator"], found["date"], found["rights"]), ("The New Road", "A. Maker", "1880", "Public domain"))

    def test_it_stops_when_the_record_does_not_say_it_is_free(self):
        found = add_image.from_loc("https://www.loc.gov/item/1/", get=lambda url: json.dumps(self.LOC))
        for given in ({"rights": "CC BY-SA 3.0"}, {"date": "1934"}, {"date": "undated"}):
            with self.assertRaises(SystemExit):
                add_image.record(found, self.options(**given))
        self.assertEqual(add_image.record(found, self.options(date="1942", us_government=True))["date"], "1942")

    def test_the_picture_is_brought_under_the_limits(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        import io
        import random
        rng = random.Random(1)
        small = Image.new("RGB", (300, 200))
        small.putdata([(v, v, v) for v in (rng.randrange(256) for _ in range(300 * 200))])
        raw = io.BytesIO()
        small.resize((1800, 1200)).save(raw, "PNG")
        data, size, picture = add_image.prepare(raw.getvalue(), crop=(0, 0, 100, 50))
        self.assertLessEqual(len(data), S.MAX_BYTES)
        self.assertLessEqual(size[0], S.MAX_WIDTH)
        self.assertAlmostEqual(size[0] / size[1], 3, places=1)
        self.assertEqual(S.webp_size(data), size)
        self.assertEqual(picture.mode, "L")


if __name__ == "__main__":
    unittest.main()
