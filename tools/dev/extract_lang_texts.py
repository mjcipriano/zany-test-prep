"""Extract the public-domain passages of AP English Language from their source files.

    python3 -I tools/dev/extract_lang_texts.py SOURCES > tools/content_gen/lang_texts.py

SOURCES is a folder that holds shallow clones of the repositories named in PLAN (Project
Gutenberg texts mirrored by the GITenberg organization on GitHub, and Standard Ebooks), and
pg<number>.txt, a plain text as gutenberg.org serves it.
Nothing is typed from memory: a passage is the run of source text between two phrases,
with only line wrapping, quotation marks, dashes, italics and editors' notes normalized.
Every change to a word is in FIXES and is a printing or transcription slip of the source.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

# key: (file inside SOURCES, encoding, first words, last words, credit)
PLAN = {
    "neave": ("Memoirs-of-Benjamin-Franklin--Written-by-Himself-Volume-II--of-2-With-his-Most-Interesting-Es__40236/40236-8.txt",
              "latin-1", "I cannot be of opinion with you, that it is too late", "so advantageous an art, which, once learned, is never forgotten.", {
        "author": "Benjamin Franklin", "title": "letter to Oliver Neave on learning to swim", "year": 1769,
        "published": "Experiments and Observations on Electricity (London, 1769), as Letter XLIV, without a date",
        "checked": "https://www.gutenberg.org/ebooks/48137"}),
    "idler": ("The-Works-of-Samuel-Johnson-Volume-04--13-The-Adventurer--The-Idler_12050/12050-8.txt",
              "latin-1", "But idleness predominates in many lives where it is not suspected;", "betake himself to rational and useful diligence.", {
        "author": "Samuel Johnson", "title": "The Idler, No. 31", "year": 1758,
        "published": "The Universal Chronicle (London), 18 November 1758",
        "checked": "https://en.wikipedia.org/wiki/The_Idler_(1758%E2%80%931760)"}),
    "ingrafting": ("montagu2/17520.txt",
                   "latin-1", "THOSE dreadful stories you have heard", "admire the heroism in the heart of Your friend, &c.", {
        "author": "Lady Mary Wortley Montagu", "title": "letter to Sarah Chiswell from Adrianople", "year": 1763,
        "published": "written 1 April 1717; first printed in Letters of the Right Honourable Lady M--y W---y M----e (London, 1763)",
        "checked": "https://en.wikipedia.org/wiki/Turkish_Embassy_Letters"}),
    "variety": ("Notes-on-NursingWhat-It-Is-and-What-It-Is-Not_17366/17366-8.txt",
              "latin-1", "The effect in sickness of beautiful objects,", "look without being unpleasant, he is exercising self-control.", {
        "author": "Florence Nightingale", "title": "Notes on Nursing", "year": 1859,
        "published": "Notes on Nursing: What It Is, and What It Is Not (London: Harrison, 1859; New York: Appleton, 1860)",
        "checked": "https://en.wikipedia.org/wiki/Notes_on_Nursing"}),
    "chalk": ("Discourses--Biological--amp--Geological--13-Essays_10060/10060-8.txt",
              "latin-1", "What is this wide-spread component of the surface of the earth?", "the earth-kettle, which is kept pretty hot below.", {
        "author": "Thomas Henry Huxley", "title": "On a Piece of Chalk", "year": 1868,
        "published": "lecture to the working men of Norwich, 26 August 1868; Macmillan's Magazine, 1868",
        "checked": "https://en.wikipedia.org/wiki/On_a_Piece_of_Chalk"}),
    "german": ("A-Tramp-Abroad_119/119-h/119-h.htm",
               "utf-8", "I went often to look at the collection of curiosities in Heidelberg", "but that this exception is not extended to anything but rain.", {
        "author": "Mark Twain", "title": "The Awful German Language", "year": 1880,
        "published": "A Tramp Abroad (Hartford: American Publishing Company, 1880), Appendix D",
        "checked": "https://en.wikipedia.org/wiki/The_Awful_German_Language"}),
    "retrospection": ("zitkala-sa_american-indian-stories/src/epub/text/an-indian-teacher-among-indians.xhtml",
                      "utf-8", "Leaving my mother, I returned to the school in the East.", "beneath this semblance of civilization.", {
        "author": "Zitkala-Ša", "title": "An Indian Teacher Among Indians", "year": 1900,
        "published": "The Atlantic Monthly, vol. 85 (1900); collected in American Indian Stories (1921), the text used",
        "checked": "https://en.wikipedia.org/wiki/Zitkala-Sa"}),
    "atalanta": ("w-e-b-du-bois_the-souls-of-black-folk/src/epub/text/of-the-wings-of-atalanta.xhtml",
                 "utf-8", "The hundred hills of Atlanta are not all crowned with factories.", "on which is built the kindergarten’s A.B.C.", {
        "author": "W. E. B. Du Bois", "title": "The Souls of Black Folk", "year": 1903,
        "published": "The Souls of Black Folk (Chicago: McClurg, 1903), chapter V, “Of the Wings of Atalanta”",
        "checked": "https://en.wikipedia.org/wiki/The_Souls_of_Black_Folk"}),
    "touch": ("The-World-I-Live-In_27683/27683-8.txt",
              "latin-1", "SOME months ago, in a newspaper which announced", "are to be felt everywhere in the house.", {
        "author": "Helen Keller", "title": "The World I Live In", "year": 1908,
        "published": "The World I Live In (New York: Century, October 1908), chapter IV, “The Power of Touch”",
        "checked": "https://en.wikipedia.org/wiki/Helen_Keller"}),
    "patron": ("The-Common-Reader_64457/64457-0.txt",
               "utf-8", "Young men and women beginning to write are generally given", "But the night comes and these flowers fade.", {
        "author": "Virginia Woolf", "title": "The Patron and the Crocus", "year": 1925,
        "published": "The Common Reader (New York: Harcourt, Brace, 1925)",
        "checked": "https://www.gutenberg.org/ebooks/64457"}),
    "windstorm": ("pg10012.txt",
                  "utf-8", "One of the most beautiful and exhilarating storms I ever enjoyed", "so fresh, so joyous, so immortal.", {
        "author": "John Muir", "title": "A Wind-Storm in the Forests", "year": 1894,
        "published": "The Mountains of California (New York: Century, 1894), chapter X; an earlier form in Scribner's Monthly, 1878",
        "checked": "https://en.wikipedia.org/wiki/John_Muir"}),
}

# (key, as in the source, as shown): slips of the source file and small capitals, nothing else
FIXES = [
    ("ingrafting", "THOSE dreadful", "Those dreadful"), ("ingrafting", " (sic)", ""),
    ("ingrafting", "as can ly upon", "as can lie upon"), ("touch", "SOME months ago", "Some months ago"),
    ("retrospection", "hookwinked", "hoodwinked"), ("german", "“regen (rain)", "“Regen (rain)"),
]
# Paragraph breaks added to a long paragraph, for reading on a phone: (key, first words of the new paragraph).
# The second is where the edition of 1925 (Lewis Melville, Project Gutenberg 10590) also breaks.
BREAKS = [("ingrafting", "The Grecians have commonly"), ("ingrafting", "I am patriot enough"),
          ("german", "For instance, my book inquires"), ("german", "Very well, I begin to cipher"),
          ("german", "Having completed the grammatical horoscope"), ("atalanta", "In a half-dozen classrooms")]
# a passage may leave out runs of its source, and says so: (first words, last words, what the reader is told)
CUTS = {
    "neave": [("I will, however, take this opportunity of repeating", "he would find them very heavy indeed.",
               "[Franklin then lists seven facts about how the body floats.]")],
    "windstorm": [("It was still early morning when I found myself", "giving rise to storm effects indescribably glorious.",
                   "[Muir walks through the woods all morning, listening to the trees.]"),
                  ("Excepting only the shadows there was nothing somber", "may behold of these storm-streams of air in the mountain woods.",
                   "[From his perch he describes the colors, the sounds and the scents of the storm.]")],
}


def plain(raw, is_html):
    if is_html:
        raw = re.sub(r"<head>.*?</head>", "", raw, flags=re.S)
        raw = re.sub(r"<a [^>]*noteref[^>]*>.*?</a>", "", raw, flags=re.S)
        raw = re.sub(r"\s+", " ", raw)
        raw = re.sub(r"</?(?:p|h\d|div|section|blockquote|header|hgroup|li|table|tr|td|br)\b[^>]*>", "\n\n", raw)
        raw = html.unescape(re.sub(r"<[^>]+>", "", raw))
    raw = raw.replace("\r", "").replace("\u2060", "").replace("\ufeff", "")
    raw = re.sub(r"\[(?:Sidenote|Illustration):[^\]]*\]", "", raw)
    raw = re.sub(r"\[\d+\]", "", raw)                      # note marks
    raw = re.sub(r"_([^_]+)_", r"\1", raw)                 # italics
    raw = re.sub(r"(\w)-\n(\w)", r"\1-\2", raw)            # a hyphen at the end of a line
    paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n", raw)]
    text = "\n\n".join(p for p in paragraphs if p)
    text = re.sub(r"\s*--\s*", "—", text)
    text = re.sub(r"(^|[\s(—\[“])\"", r"\1“", text).replace("\"", "”")
    text = re.sub(r"(^|[\s(—\[“])'", r"\1‘", text).replace("'", "’")
    return text


def curly(phrase):
    phrase = re.sub(r"(^|[\s(—])\"", r"\1“", phrase).replace("\"", "”")
    return phrase.replace("'", "’")


def extract(folder, key):
    path, encoding, first, last, _ = PLAN[key]
    text = plain((folder / path).read_text(encoding=encoding), path.endswith(("html", "htm")))
    flat_first, flat_last = curly(first), curly(last)
    start = text.index(flat_first)
    end = text.index(flat_last, start) + len(flat_last)
    out = text[start:end]
    for k, old, new in FIXES:
        if k == key:
            assert old in out, (k, old)
            out = out.replace(old, new)
    for k, words in BREAKS:
        if k == key:
            assert out.count(" " + words) == 1, (k, words)
            out = out.replace(" " + words, "\n\n" + words)
    for a, b, note in CUTS.get(key, ()):
        i, j = out.index(a), out.index(b) + len(b)
        out = out[:i] + note + out[j:]
    return out


def main(folder):
    lines = ['"""Public-domain passages for AP English Language, written by tools/dev/extract_lang_texts.py.', "",
             "Do not edit or retype by hand: the wording is the source's. CREDITS records for each text its",
             "author, the year shown to students, where it was first published, the page where that was",
             "checked and the file it was taken from. United States public domain as of 2026: first",
             'published in 1930 or earlier.', '"""', "", "PUBLIC_DOMAIN_THROUGH = 1930", "", "TEXTS = {"]
    for key in PLAN:
        lines.append(f"    {key!r}: (")
        paragraphs = extract(folder, key).split("\n\n")
        for n, p in enumerate(paragraphs):
            lines.append(f"        {p + (chr(10) * 2 if n < len(paragraphs) - 1 else '')!r}")
        lines.append("    ),")
    lines += ["}", "", "CREDITS = {"]
    for key, (path, _, _, _, credit) in PLAN.items():
        lines.append(f"    {key!r}: {{")
        for field, value in credit.items():
            lines.append(f"        {field!r}: {value!r},")
        if path.startswith("pg"):                      # the plain text that gutenberg.org serves
            number = path[2:-4]
            lines.append(f"        'source': {f'https://www.gutenberg.org/cache/epub/{number}/{path}'!r},")
            lines.append("    },")
            continue
        repo, rest = path.split("/", 1)
        owner = "standardebooks" if "/epub/" in path else "GITenberg"
        repo = {"montagu2": "Letters-of-the-Right-Honourable-Lady-M-y-W-y-M-eWritten-during-Her-Travels-in-Europe-Asia-and__17520"}.get(repo, repo)
        lines.append(f"        'source': {f'https://github.com/{owner}/{repo}/blob/master/{rest}'!r},")
        lines.append("    },")
    lines.append("}")
    print("\n".join(lines))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
