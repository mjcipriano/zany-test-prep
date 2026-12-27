"""Rebuild tools/content_gen/lit_texts.py from Project Gutenberg plain-text editions.

Run in a folder holding these files, downloaded from the GITenberg mirror
(github.com/GITenberg/<title>_<number>) or from gutenberg.org:

    carol.txt 46 A Christmas Carol        chopin.txt 160 The Awakening and Selected Short Stories
    pp.txt 1342 Pride and Prejudice       earnest.txt 844 The Importance of Being Earnest
    mm.txt 145 Middlemarch                hod.txt 219 Heart of Darkness
    obev.txt 66619 The Oxford Book of English Verse    golden.txt 19221 The Golden Treasury
    hardy.txt 3168 Poems of the Past and the Present   sonnets.txt 1041 Shakespeare's Sonnets
    whitman.txt 1322 Leaves of Grass      dunbar.txt 18338 Complete Poems of Paul Laurence Dunbar
    yeats.txt 32491 The Wild Swans at Coole            mansfield.txt 1429 The Garden Party
    joyce.txt 2814 Dubliners              glaspell.txt 10623 Plays

The wording is the source's. Only line wrapping, quotation marks, dashes and
italic markers are normalised. Never retype a text by hand.

Second batch (lit_texts2.py, 24 more texts). Their files are listed in FILES2 with
the address each came from; `python3 extract_lit_texts.py --fetch` downloads any
that are missing, and `--new` builds lit_texts2.py alone (no first-batch files
needed). Plain-text files are GITenberg mirrors of Project Gutenberg; .xhtml files
are Standard Ebooks transcriptions, which Standard Ebooks dedicates to the public
domain (CC0) and which are converted to plain lines by se_lines().

Public domain, United States, checked December 2026: a work first published in
1930 or earlier is out of copyright (95 years from publication, counted to the
end of the year; works of 1930 entered on 1 January 2026). Sources for the rule,
both read on 16 December 2026: Duke Center for the Study of the Public Domain,
"Public Domain Day 2026" (https://cspd.law.duke.edu/publicdomainday/2026), which
names As I Lay Dying among the works of 1930, and Cornell University Library,
"Copyright Term and the Public Domain" (https://guides.library.cornell.edu/copyright/publicdomain:
first published "Before 1931", in the United States or abroad: in the public domain).
A translation has its own term, counted from the translation's publication. Each
text in NEW records its first publication and the page on which that date was
read; where a detail could not be confirmed the entry says so. The rule is for
the United States only: several of these authors died after 1955, so their work
is still protected in countries that count 70 years from the author's death.

Third batch (lit_texts3.py, 14 texts, December 2026). FILES3 names each file at the
commit it was read at; `python3 extract_lit_texts.py --third` downloads what is missing
into the folder it runs in and writes lit_texts3.py alone. The rule is the same (first
published in 1930 or earlier) and so are the changes made to a text, with two additions:
Tagore's single quotation marks are curled as single marks, and the indented lines of
Marianne Moore's "The Fish" keep their indentation, which is part of the poem's shape.
"""
import re
def lines(f): return open(f, encoding='utf-8').read().split('\n')
def find(ls, s, start=0):
    for i in range(start, len(ls)):
        if s in ls[i]: return i
    raise SystemExit('missing ' + s)
def quotes(t):
    t = t.replace('--', '—').replace("'", '’')
    out, open_ = [], True
    for ch in t:
        if ch == '"':
            out.append('“' if open_ else '”'); open_ = not open_
        else: out.append(ch)
    assert open_, t[:60]
    return ''.join(out)
def prose(f, first, last, start_at=None, end_at=None):
    ls = lines(f); a = find(ls, first); b = find(ls, last, a)
    chunk = ls[a:b + 1]
    if start_at: chunk[0] = chunk[0][chunk[0].index(start_at):]
    if end_at: chunk[-1] = chunk[-1][:chunk[-1].index(end_at) + len(end_at)]
    paras = [' '.join(x.strip() for x in p.split('\n')) for p in '\n'.join(chunk).split('\n\n') if p.strip()]
    paras = [re.sub(r'_([^_]+)_', r'\1', re.sub(r'\s+', ' ', p)).strip() for p in paras]
    return quotes('\n\n'.join(paras))
def poem(f, first, last, occurrence=0):
    ls = lines(f); a = find(ls, first)
    for _ in range(occurrence): a = find(ls, first, a + 1)
    b = find(ls, last, a)
    out = [x.strip() for x in ls[a:b + 1]]
    return quotes('\n'.join(out)).replace('\n\n\n', '\n\n')
def first_eighteen():
    T = {}
    T['carol'] = prose('carol.txt', 'tight-fisted hand at the grind', 'to Scrooge.')
    T['stockings'] = prose('chopin.txt', 'Little Mrs. Sommers one day found', 'came.')
    T['bennet'] = prose('pp.txt', 'It is a truth universally', 'party.”')
    T['bracknell'] = prose('earnest.txt', 'I feel bound to tell', 'Both, if necessary, I presume.', end_at='I presume.')
    T['brooke'] = prose('mm.txt', 'Miss Brooke had that kind of beauty', 'required for expenses more distinctive of rank.', end_at='rank.')
    T['thames'] = prose('hod.txt', 'The sea-reach of the Thames', 'idol.', end_at='idol.')
    T['daffodils'] = poem('obev.txt', 'I wander’d lonely as a cloud', 'And dances with the daffodils.')
    T['ozymandias'] = poem('golden.txt', 'I met a traveller from an antique land', 'The lone and level sands stretch far away.')
    T['thrush'] = poem('hardy.txt', 'I LEANT upon a coppice gate', 'And I was unaware.').replace('I LEANT', 'I leant')
    T['fears'] = poem('obev.txt', 'When I have fears that I may cease to be', 'Till Love and Fame to nothingness do sink.')
    T['sonnet73'] = poem('sonnets.txt', 'That time of year thou mayst in me behold', 'To love that well, which thou must leave ere long.')
    T['death'] = poem('obev.txt', 'Death, be not proud, though some have call', 'Death, thou shalt die!')
    T['astronomer'] = poem('whitman.txt', "When I heard the learn'd astronomer,", "Look'd up in perfect silence at the stars.").replace('with much\napplause', 'with much applause')
    T['mask'] = poem('dunbar.txt', 'We wear the mask that grins and lies,', 'We wear the mask!')
    T['swans'] = poem('yeats.txt', 'The trees are in their autumn beauty,', 'To find they have flown away?')
    T['brill'] = prose('mansfield.txt', 'Although it was so brilliantly fine', 'and smiled.')
    T['araby'] = prose('joyce.txt', 'I could not find any sixpenny entrance', 'anguish and anger.')
    T['trifles'] = prose('glaspell.txt', 'MRS PETERS: (_to the other woman_) Oh, her fruit', "for John Wright's being in it.")
    import pprint
    import os
    OUT = os.environ.get('LIT_TEXTS_OUT', 'lit_texts.py')
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('"""Public-domain texts for AP English Literature, taken from Project Gutenberg editions.\n\n'
                 'Extracted by script so the wording is the source\'s; only line wrapping, quotation\n'
                 'marks and dashes were normalised. Do not retype these by hand.\n"""\n\nTEXTS = {\n')
        for k, v in T.items():
            fh.write(f'    {k!r}: (\n')
            for para in v.split('\n'):
                fh.write(f'        {para + chr(10)!r}\n')
            fh.write('    ),\n')
        fh.write('}\nTEXTS = {k: "".join(v).rstrip("\\n") for k, v in TEXTS.items()}\n')
    for k, v in T.items(): print(k, len(v.split()), 'words')



# ------------------------------------------------------------------ second batch
import os, sys
import xml.etree.ElementTree as ET

_RAW = 'https://raw.githubusercontent.com/'
_PG = _RAW + 'GITenberg/{}/master/{}'
_SE = _RAW + 'standardebooks/{}/master/src/epub/text/{}'
# local file name: where it came from
FILES2 = {
    'weary.txt': _PG.format('The-weary-blues_74745', '74745-0.txt'),
    'mountain.txt': _PG.format('Mountain-Interval_29345', '29345.txt'),
    'harlem.txt': _PG.format('Harlem-Shadows-The-Poems-of-Claude-McKay_64989', '64989-0.txt'),
    'dickinson.txt': _PG.format('Poems-by-Emily-Dickinson-Three-Series-Complete_12242', '12242.txt'),
    'harp.txt': _PG.format('The-harp-weaver-and-other-poems_59474', '59474.txt'),
    'color.txt': _PG.format('Color_70543', '70543-0.txt'),
    'hopkins8.txt': _PG.format('Poems-of-Gerard-Manley-HopkinsNow-First-Published_22403', '22403-8.txt'),
    'browning.txt': _PG.format('Browning-s-Shorter-Poems_16376', '16376.txt'),
    'spring.txt': _PG.format('Mrs-Spring-Fragrance_62940', '62940-0.txt'),
    'wallpaper.txt': _PG.format('The-Yellow-Wallpaper_1952', '1952-0.txt'),
    'gatsby.txt': _PG.format('The-Great-Gatsby_64317', '64317-0.txt'),
    'owen.xhtml': _SE.format('wilfred-owen_poetry', 'poetry.xhtml'),
    'eliot.xhtml': _SE.format('t-s-eliot_poetry', 'poetry.xhtml'),
    'janeeyre.xhtml': _SE.format('charlotte-bronte_jane-eyre', 'chapter-1.xhtml'),
    'antonia.xhtml': _SE.format('willa-cather_my-antonia', 'chapter-1-2.xhtml'),
    'dolls.xhtml': _SE.format('henrik-ibsen_a-dolls-house_r-farquharson-sharp', 'act-3.xhtml'),
    'catrain.xhtml': _SE.format('ernest-hemingway_short-fiction', 'cat-in-the-rain.xhtml'),
    'john.xhtml': _SE.format('w-e-b-du-bois_the-souls-of-black-folk', 'of-the-coming-of-john.xhtml'),
    'dalloway.xhtml': _SE.format('virginia-woolf_mrs-dalloway', 'mrs-dalloway.xhtml'),
    'aild.xhtml': _SE.format('william-faulkner_as-i-lay-dying', 'chapter-1.xhtml'),
    'macbeth.xhtml': _SE.format('william-shakespeare_macbeth', 'act-1.xhtml'),
    'quicksand.xhtml': _SE.format('nella-larsen_quicksand', 'chapter-1.xhtml'),
}   # 'obev.txt' (first batch) is used again for Rossetti and Herbert
LATIN1 = {'hopkins8.txt'}

_X = '{http://www.w3.org/1999/xhtml}'
_EP = '{http://www.idpf.org/2007/ops}type'
def _inline(el):
    """An element's text: stage directions in square brackets, note marks dropped."""
    out = [el.text or '']
    for c in el:
        kind = c.get(_EP) or ''
        if c.tag == _X + 'br': out.append('\n')
        elif 'noteref' in kind: pass
        elif 'stage-direction' in kind: out.append('[' + _inline(c).strip() + ']')
        else: out.append(_inline(c))
        out.append(c.tail or '')
    return ''.join(out)
def _flat(s):
    # Standard Ebooks typography: word joiners before dashes, hair spaces between quotation marks
    s = s.replace('⁠', '').replace(' ', '').replace(' ', ' ').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()
def _verse(p): return [_flat(_inline(s)) for s in p.findall(_X + 'span')]
def se_lines(f):
    """A Standard Ebooks XHTML file as plain lines: a paragraph is one line followed by
    a blank one, a line of verse is a line, a speech in a play is 'Name. words'."""
    out = []
    def block(el):
        tag = el.tag.replace(_X, '')
        if tag in ('h1', 'h2', 'h3', 'h4'):
            out.extend([_flat(''.join(el.itertext())), ''])
        elif tag == 'p':
            out.extend((_verse(el) if el.find(_X + 'span') is not None and not (el.text or '').strip()
                        else [_flat(_inline(el))]) + [''])
        elif tag == 'tr':
            cells = el.findall(_X + 'td'); who = ''
            if cells and 'persona' in (cells[0].get(_EP) or ''):
                who = _flat(_inline(cells[0])); cells = cells[1:]
            for td in cells:
                if td.find(_X + 'p') is not None:              # a speech in verse
                    if who: out.append(who + '.')
                    for p in td.findall(_X + 'p'): out.extend(_verse(p))
                    out.append('')
                elif _flat(_inline(td)):
                    out.extend([(who + '. ' if who else '') + _flat(_inline(td)), ''])
        else:
            for c in el: block(c)
    block(ET.parse(f).getroot().find(_X + 'body'))
    return out
_first_lines = lines
def lines(f):
    if f.endswith('.xhtml'): return se_lines(f)
    if f in LATIN1: return open(f, encoding='latin-1').read().split('\n')
    return _first_lines(f)
def upto(t, end): return t[:t.index(end) + len(end)]
def led(f, first, last, lead):
    """poem(), starting `lead` lines above the line that holds `first` (a speaker's name)."""
    ls = lines(f); a = find(ls, first) - lead; b = find(ls, last, a)
    return quotes('\n'.join(x.strip() for x in ls[a:b + 1])).replace('\n\n\n', '\n\n')
def unnumbered(t):
    """Browning's Shorter Poems (a school edition) prints line numbers and 'deg.' note marks."""
    return '\n'.join(re.sub(r'\s+(deg\.)?\d+$', '', x).replace(' deg.', '') for x in t.split('\n'))

# key: (author, title, year shown, first publication and where the date was checked, text)
NEW = {}
def new(key, author, title, year, published, checked, file, text):
    assert year <= 1930, key
    NEW[key] = dict(author=author, title=title, year=year, published=published, checked=checked,
                    source={**FILES2, **FILES3}.get(file, 'GITenberg/The-Oxford-Book-of-English-Verse (obev.txt, first batch)'), text=text)

def second_batch():
    # ---- poems
    new('mother', 'Langston Hughes', 'Mother to Son', 1922,
        'The Crisis, 1922; collected in The Weary Blues (Knopf, 1926), the text used',
        'https://en.wikipedia.org/wiki/Mother_to_Son', 'weary.txt',
        # the Gutenberg transcription drops a letter here; line 19 and the Standard Ebooks text read "climbin'"
        poem('weary.txt', 'Well, son, I’ll tell you:', 'And life for me ain’t been no crystal stair.').replace('a-cimbin’', 'a-climbin’'))
    new('uphill', 'Christina Rossetti', 'Up-Hill', 1862,
        'Goblin Market and Other Poems (Macmillan, 1862); an earlier magazine printing of 1861 is reported but was not '
        'confirmed. Text from The Oxford Book of English Verse (1900)',
        'https://en.wikipedia.org/wiki/Goblin_Market_and_Other_Poems', 'obev.txt',
        poem('obev.txt', 'Does the road wind uphill all the way?', 'Yea, beds for all who come.'))
    new('road', 'Robert Frost', 'The Road Not Taken', 1915,
        'The Atlantic Monthly, August 1915; Mountain Interval (Holt, 1916), the text used',
        'https://en.wikipedia.org/wiki/The_Road_Not_Taken', 'mountain.txt',
        poem('mountain.txt', 'Two roads diverged in a yellow wood,', 'And that has made all the difference.').replace('_', ''))
    new('mustdie', 'Claude McKay', 'If We Must Die', 1919,
        'The Liberator, July 1919; Harlem Shadows (Harcourt, Brace, 1922), the text used',
        'https://en.wikipedia.org/wiki/If_We_Must_Die', 'harlem.txt',
        poem('harlem.txt', 'If we must die, let it not be like hogs', 'Pressed to the wall, dying, but fighting back!'))
    new('bird', 'Emily Dickinson', '“A bird came down the walk”', 1891,
        'Poems: Second Series, ed. T. W. Higginson and Mabel Loomis Todd (Roberts Brothers, 1891), the text used',
        'https://en.wikipedia.org/wiki/A_Bird_came_down_the_Walk', 'dickinson.txt',
        poem('dickinson.txt', 'A bird came down the walk:', 'Leap, plashless, as they swim.').replace(', —', ',—'))
    new('dulce', 'Wilfred Owen', 'Dulce et Decorum Est', 1920,
        'Poems, ed. Siegfried Sassoon (Chatto & Windus, 1920); drafted October 1917, revised early 1918',
        'https://en.wikipedia.org/wiki/Dulce_et_Decorum_est', 'owen.xhtml',
        poem('owen.xhtml', 'Bent double, like old beggars under sacks,', 'Pro patria mori.'))
    new('lips', 'Edna St. Vincent Millay', '“What lips my lips have kissed”', 1920,
        'Vanity Fair, November 1920; The Harp-Weaver and Other Poems (Harper, 1923), the text used',
        'https://rpo.library.utoronto.ca/content/sonnets-1923', 'harp.txt',
        poem('harp.txt', 'What lips my lips have kissed, and where, and', 'A little while, that in me sings no more.')
        .replace('and where, and\nwhy,', 'and where, and why,'))
    new('marvel', 'Countee Cullen', 'Yet Do I Marvel', 1925,
        'Color (Harper & Brothers, 1925)',
        'https://en.wikipedia.org/wiki/Countee_Cullen', 'color.txt',
        poem('color.txt', 'I doubt not God is good, well-meaning, kind,', 'To make a poet black, and bid him sing!'))
    new('preludes', 'T. S. Eliot', 'Preludes', 1917,
        'Prufrock and Other Observations (1917); an earlier printing of two parts in Blast (1915) is reported but was '
        'not confirmed',
        'https://en.wikipedia.org/wiki/Prufrock_and_Other_Observations', 'eliot.xhtml',
        led('eliot.xhtml', 'The winter evening settles down', 'Gathering fuel in vacant lots.', 2))
    new('margaret', 'Gerard Manley Hopkins', 'Spring and Fall', 1918,
        'Poems of Gerard Manley Hopkins, ed. Robert Bridges (Humphrey Milford, 1918), the text used; its note 31 '
        'dates the poem "Lydiate, Lancashire, Sept. 7, 1880"',
        'https://en.wikipedia.org/wiki/Gerard_Manley_Hopkins', 'hopkins8.txt',
        poem('hopkins8.txt', 'RGAR', 'It is Margaret you mourn for.').replace('MÁRGARÉT', 'Márgarét'))
    new('duchess', 'Robert Browning', 'My Last Duchess', 1842,
        'Dramatic Lyrics (Bells and Pomegranates, no. III; Moxon, 1842)',
        'https://en.wikipedia.org/wiki/My_Last_Duchess', 'browning.txt',
        unnumbered(poem('browning.txt', "That's my last Duchess painted on the wall,", 'Which Claus of Innsbruck')))
    new('pulley', 'George Herbert', 'The Pulley', 1633,
        'The Temple (Cambridge, 1633). Text from The Oxford Book of English Verse (1900)',
        'https://en.wikipedia.org/wiki/George_Herbert', 'obev.txt',
        poem('obev.txt', 'When God at first made Man,', 'May toss him to My breast.'))
    # ---- prose fiction and drama
    new('reed', 'Charlotte Brontë', 'Jane Eyre', 1847,
        'Smith, Elder & Co., London, October 1847 (as by “Currer Bell”)',
        'https://en.wikipedia.org/wiki/Jane_Eyre', 'janeeyre.xhtml',
        prose('janeeyre.xhtml', 'John Reed was a schoolboy of fourteen years old', 'Roman emperors!'))
    new('garden', 'Willa Cather', 'My Ántonia', 1918,
        'Houghton Mifflin, Boston, 1918',
        'https://en.wikipedia.org/wiki/My_%C3%81ntonia', 'antonia.xhtml',
        prose('antonia.xhtml', 'I can remember exactly how the country looked', 'it comes as naturally as sleep.'))
    new('landfree', 'Sui Sin Far (Edith Maude Eaton)', '“In the Land of the Free”', 1909,
        'First published 1909 (reported as The Independent, 2 September 1909; the magazine was not confirmed); '
        'Mrs. Spring Fragrance (A. C. McClurg, Chicago, 1912), the text used',
        'https://ebsco.com/research-starters/literature-and-writing/land-free-sui-sin-far', 'spring.txt',
        prose('spring.txt', '“This is thy son,” announced the happy Lae Choo.', 'complied with.'))
    new('doll', 'Henrik Ibsen, translated by R. Farquharson Sharp', 'A Doll’s House', 1910,
        'Play: Copenhagen, December 1879. This translation: A Doll’s House and Two Other Plays, Everyman’s Library '
        '(J. M. Dent, London, and E. P. Dutton, New York, no. 494, 1910; the Internet Archive scan that Standard '
        'Ebooks used, archive.org/details/dollshousetwooth00ibseuoft, is a printing dated [1911])',
        'https://ca.biblio.com/book/dolls-house-two-other-plays-everymans/d/1404747705', 'dolls.xhtml',
        prose('dolls.xhtml', 'Isn’t there one thing that strikes you as strange', 'And that is why I am going to leave you now.'))
    new('wallpaper', 'Charlotte Perkins Gilman', '“The Yellow Wallpaper”', 1892,
        'The New England Magazine, January 1892',
        'https://en.wikipedia.org/wiki/The_Yellow_Wallpaper', 'wallpaper.txt',
        prose('wallpaper.txt', 'It is very seldom that mere ordinary people', 'ungrateful not to value it more.'))
    new('catrain', 'Ernest Hemingway', '“Cat in the Rain”', 1925,
        'In Our Time (Boni & Liveright, New York, 1925)',
        'https://en.wikipedia.org/wiki/Cat_in_the_Rain', 'catrain.xhtml',
        prose('catrain.xhtml', 'With the maid holding the umbrella over her', 'the padrone asked me to bring this for the Signora.'))
    new('gatsby', 'F. Scott Fitzgerald', 'The Great Gatsby', 1925,
        'Charles Scribner’s Sons, New York, April 1925',
        'https://en.wikipedia.org/wiki/The_Great_Gatsby', 'gatsby.txt',
        prose('gatsby.txt', 'She turned her head as there was a light dignified knocking', 'sitting in there all alone.”'))
    new('john', 'W. E. B. Du Bois', '“Of the Coming of John,” The Souls of Black Folk', 1903,
        'The Souls of Black Folk (A. C. McClurg, Chicago, 1903), chapter XIII',
        'https://en.wikipedia.org/wiki/The_Souls_of_Black_Folk', 'john.xhtml',
        prose('john.xhtml', 'He was pushed toward the ticket-office', 'natural-born fool', end_at='natural-born fool.”'))
    new('dalloway', 'Virginia Woolf', 'Mrs. Dalloway', 1925,
        'Hogarth Press, London, and Harcourt, Brace, New York, May 1925',
        'https://en.wikipedia.org/wiki/Mrs_Dalloway', 'dalloway.xhtml',
        prose('dalloway.xhtml', 'Mrs. Dalloway said she would buy the flowers herself.', 'this moment of June.'))
    new('darl', 'William Faulkner', 'As I Lay Dying', 1930,
        'Jonathan Cape and Harrison Smith, New York, October 1930; public domain in the United States since 1 January 2026',
        'https://cspd.law.duke.edu/publicdomainday/2026', 'aild.xhtml',
        prose('aild.xhtml', 'Jewel and I come up from the field', 'of the adze.'))
    new('macbeth', 'William Shakespeare', 'Macbeth', 1623,
        'First Folio, London, 1623; written about 1606',
        'https://en.wikipedia.org/wiki/Macbeth', 'macbeth.xhtml',
        upto(led('macbeth.xhtml', 'If it were done when ’tis done', 'And we’ll not fail.', 1), 'And we’ll not fail.'))
    new('helga', 'Nella Larsen', 'Quicksand', 1928,
        'New York, 1928 (publisher reported as Alfred A. Knopf; not confirmed)',
        'https://en.wikipedia.org/wiki/Quicksand_(Larsen_novel)', 'quicksand.xhtml',
        prose('quicksand.xhtml', 'Helga Crane tried not to think of her work', '“No, forever!” she said aloud.'))

    write_new('LIT_TEXTS2_OUT', 'lit_texts2.py', '"""More public-domain texts for AP English Literature (second batch).\n\n'
              'Written by tools/audit/extract_lit_texts.py from Project Gutenberg editions (GITenberg mirrors)\n'
              'and Standard Ebooks transcriptions, so the wording is the source\'s; only line wrapping,\n'
              'quotation marks, dashes and italic markers were normalised. Do not retype these by hand.\n\n'
              'CREDITS records, for each text, its author, the year shown to students, where and when it\n'
              'was first published, the page where that date was checked, and the file it was taken from.\n'
              'United States public domain as of 2026: first published in 1930 or earlier.\n"""\n\nTEXTS = {\n')

def write_new(variable, name, heading):
    out = os.environ.get(variable, name)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(heading)
        for k, v in NEW.items():
            fh.write(f'    {k!r}: (\n')
            for para in v['text'].split('\n'):
                fh.write(f'        {para + chr(10)!r}\n')
            fh.write('    ),\n')
        fh.write('}\nTEXTS = {k: "".join(v).rstrip("\\n") for k, v in TEXTS.items()}\n\nPUBLIC_DOMAIN_THROUGH = 1930\n\nCREDITS = {\n')
        for k, v in NEW.items():
            fh.write(f'    {k!r}: {{\n')
            for field in ('author', 'title', 'year', 'published', 'checked', 'source'):
                fh.write(f'        {field!r}: {v[field]!r},\n')
            fh.write('    },\n')
        fh.write('}\n')
    for k, v in NEW.items(): print(k, len(v['text'].split()), 'words')

# ------------------------------------------------------------------- third batch
def _at(repo, sha, path): return _RAW + f'{repo}/{sha}/{path}'
FILES3 = {
    'bradstreet.txt': _at('GITenberg/Anne-Bradstreet-and-Her-Time_6854', 'f832dbcc334daee0b8fee3c268ee8145fc7ac630', '6854.txt'),
    'newpoetry.txt': _at('GITenberg/The-New-Poetry-An-Anthology_65807', 'a62342c554262fe509682118d65a8806fb0cc9fc', '65807-0.txt'),
    'moore.txt': _at('GITenberg/Poems_62833', '38673be50b04e006803f0a773b89331ce604f63b', '62833-0.txt'),
    'hungry.txt': _at('GITenberg/Hungry-Hearts_41232', '529cb8b982e1fc788b7dab8c1f3b00469fd4b503', '41232-0.txt'),
    'fire.txt': _at('GITenberg/Fire-b-A-quarterly-devoted-to-the-younger-Negro-artists-Volume-1-Number-1_71448',
                    'b7dd76238b087553626c65c7ac273173d5c94afa', '71448-0.txt'),
    'mashi.txt': _at('GITenberg/Mashi-and-Other-Stories_34757', 'dbfc8d452a169f1549001ef37f7436fa05cdf61a', '34757-0.txt'),
    'williams.xhtml': _at('standardebooks/william-carlos-williams_poetry', 'a96340e105d1833adf81d9b7a82caf4a22f2e70c', 'src/epub/text/poetry.xhtml'),
    'johnson.xhtml': _at('standardebooks/georgia-douglas-johnson_poetry', '7f20880111859b3b677b7d67454dccd8a1ddec7f', 'src/epub/text/poetry.xhtml'),
    'sioux.xhtml': _at('standardebooks/zitkala-sa_american-indian-stories', '96057ee90972840963425fece5ce06a0ebe9597b',
                       'src/epub/text/the-softhearted-sioux.xhtml'),
    'fern.xhtml': _at('standardebooks/jean-toomer_cane', '2a728872d5f9b4b813ef13b92c9b1a874295e5e4', 'src/epub/text/fern.xhtml'),
    'lighthouse.xhtml': _at('standardebooks/virginia-woolf_to-the-lighthouse', 'cdd07910623bed8db6ae399ad8694cedf3b74b31',
                            'src/epub/text/chapter-1-17.xhtml'),
    'joan.xhtml': _at('standardebooks/george-bernard-shaw_saint-joan', 'd0bcf9cff55bd709b780cecdfb35179575b1b52e', 'src/epub/text/scene-5.xhtml'),
    'gulliver.xhtml': _at('standardebooks/jonathan-swift_gullivers-travels', 'be4a1b631da29fda52c10348361f8916cf623d32',
                          'src/epub/text/chapter-2-7.xhtml'),
    'squatter.txt': _at('GITenberg/The-Squatter-and-the-Don_35538', '399aa6b9f1dc5d0c3cfe829eb6a864d0eb598f91', '35538-0.txt'),
}

def single_quoted(t):
    """Dialogue in single quotation marks: an opening mark follows a space, a dash or nothing."""
    return re.sub(r"(^|[\s—(])’(?=\w)", '\\1‘', t, flags=re.M)
def no_notes(t):
    """Footnote marks ([40]) and the footnotes themselves, which stand as paragraphs of their own."""
    return re.sub(r'\[\d+\]', '', '\n\n'.join(p for p in t.split('\n\n') if not re.match(r'\[\d+\] ', p)))
def shaped(f, first, last):
    """A poem with its indentation: two spaces for each step in from the left margin."""
    ls = lines(f); a = find(ls, first); b = find(ls, last, a)
    chunk = [x.rstrip() for x in ls[a:b + 1]]
    margin = min(len(x) - len(x.lstrip()) for x in chunk if x)
    return quotes('\n'.join(x[margin:] for x in chunk))

def third_batch():
    NEW.clear()
    # ---- poems
    new('herbook', 'Anne Bradstreet', 'The Author to Her Book', 1678,
        'Several Poems (John Foster, Boston, 1678), the second edition of her book, printed after her death; text from '
        'Helen Campbell, Anne Bradstreet and Her Time (1891), which keeps the old spelling',
        'https://rpo.library.utoronto.ca/content/author-her-book', 'bradstreet.txt',
        poem('bradstreet.txt', "Thou ill-form'd offspring of my feeble brain,", 'Which caused her thus to turn thee out of door.'))
    new('blackwoman', 'Georgia Douglas Johnson', 'Black Woman', 1922,
        'The Crisis, October 1922, in an earlier version called “Motherhood”; Bronze (1922), the text used',
        'https://scalar.lehigh.edu/african-american-poetry-a-digital-anthology/editors-note-on-georgia-douglas-johnson-black-woman--motherhood',
        'johnson.xhtml', poem('johnson.xhtml', 'Don’t knock at my door, little child,', 'I must not give you birth!'))
    new('widow', 'William Carlos Williams', 'The Widow’s Lament in Springtime', 1921,
        'Sour Grapes (Four Seas Company, Boston, 1921)',
        'https://en.wikipedia.org/wiki/Sour_Grapes_(poetry_collection)',
        'williams.xhtml', poem('williams.xhtml', 'Sorrow is my own yard', 'and sink into the marsh near them.'))
    new('sunday', 'Wallace Stevens', 'Sunday Morning, parts I and II', 1915,
        'Poetry, November 1915, in five parts; text from The New Poetry: An Anthology, ed. Harriet Monroe and Alice Corbin '
        'Henderson (Macmillan, 1917), which reprints the five-part version. In Harmonium (1923), with eight parts, these are I and VIII',
        'https://en.wikipedia.org/wiki/Sunday_Morning_(poem)', 'newpoetry.txt',
        re.sub(r'\n+II\n+', '\n\n', poem('newpoetry.txt', 'Complacencies of the peignoir, and late', 'Downward to darkness, on extended wings.')))
    new('fish', 'Marianne Moore', 'The Fish', 1918,
        'The Egoist, London, August 1918; Poems (The Egoist Press, London, 1921), the text used. Printings differ '
        'in how the stanzas are divided; this one has eight of six lines',
        'https://en.wikipedia.org/wiki/The_Fish_(poem)', 'moore.txt',
        shaped('moore.txt', '    wade', 'its youth. The sea grows old in it.'))
    # ---- prose fiction and drama
    new('sioux', 'Zitkala-Ša', '“The Soft-Hearted Sioux”', 1901,
        'Harper’s Monthly Magazine, March 1901; American Indian Stories (Hayworth, Washington, 1921), the text used',
        'https://en.wikipedia.org/wiki/Zitkala-Sa', 'sioux.xhtml',
        prose('sioux.xhtml', 'Nine winters’ snows had buried deep that night', 'when the sacred man was gone.'))
    new('kitchen', 'Anzia Yezierska', '“The Lost ‘Beautifulness’”', 1920,
        'Hungry Hearts (Houghton Mifflin, Boston and New York, 1920); an earlier magazine printing was not found',
        'https://en.wikipedia.org/wiki/Hungry_Hearts_(short_story_collection)', 'hungry.txt',
        prose('hungry.txt', 'Mrs. Preston followed with keen delight Hanneh Hayyeh', 'young girl’s face.'))
    new('postmaster', 'Rabindranath Tagore, translated from the Bengali', '“The Postmaster”', 1918,
        'Bengali 1891, reported; this English text: Mashi and Other Stories (Macmillan, New York and London, 1918), whose title '
        'page says only that the stories are “Translated from the original Bengali by various writers”',
        'https://www.gutenberg.org/files/34757/34757-h/34757-h.htm', 'mashi.txt',
        single_quoted(no_notes(prose('mashi.txt', "The postmaster said: 'I am going away to-morrow, Ratan.'", 'Alas for the foolish human heart!'))))
    new('sweat', 'Zora Neale Hurston', '“Sweat”', 1926,
        'Fire!!, November 1926, its only number, the text used',
        'https://www.gutenberg.org/ebooks/71448', 'fire.txt',
        prose('fire.txt', 'for no fuss t’night Sykes', 'indifference to all that he was or did.'))
    new('joan', 'Bernard Shaw', 'Saint Joan', 1924,
        'First acted at the Garrick Theatre, New York, 28 December 1923; printed in 1924 (Constable, London; Brentano’s, New York)',
        'https://en.wikipedia.org/wiki/Saint_Joan_(play)', 'joan.xhtml',
        prose('joan.xhtml', 'You stand alone: absolutely alone,', 'If only she would keep quiet, or go home!'))
    new('gunpowder', 'Jonathan Swift', 'Gulliver’s Travels', 1726,
        'Travels into Several Remote Nations of the World (Benjamin Motte, London, 28 October 1726), part II, chapter VII',
        'https://en.wikipedia.org/wiki/Gulliver%27s_Travels', 'gulliver.xhtml',
        prose('gulliver.xhtml', 'To confirm what I have now said', 'which are not worth considering.', end_at='which are not worth considering.'))
    new('fern', 'Jean Toomer', '“Fern,” Cane', 1922,
        'The Little Review, Autumn 1922; Cane (Boni & Liveright, New York, 1923), the text used',
        'https://scalar.lehigh.edu/jean-toomers-cane-1923/fern', 'fern.xhtml',
        prose('fern.xhtml', 'One evening I walked up the Pike on purpose', 'is Fernie May Rosen.'))
    new('dinner', 'Virginia Woolf', 'To the Lighthouse', 1927,
        'Hogarth Press, London, 5 May 1927, and Harcourt, Brace, New York, 1927',
        'https://en.wikipedia.org/wiki/To_the_Lighthouse', 'lighthouse.xhtml',
        prose('lighthouse.xhtml', 'But what have I done with my life?', 'remind herself to move the tree.'))
    new('snow', 'María Amparo Ruiz de Burton', 'The Squatter and the Don', 1885,
        'San Francisco, 1885, as by “C. Loyal”; chapter XXXI, “A Snow Storm”',
        'https://en.wikipedia.org/wiki/The_Squatter_and_the_Don', 'squatter.txt',
        prose('squatter.txt', 'About midnight Don Mariano awoke, startled', 'hand-to-hand fight was raging.', end_at='hand-to-hand fight was raging.'))
    write_new('LIT_TEXTS3_OUT', 'lit_texts3.py', '"""More public-domain texts for AP English Literature (third batch).\n\n'
              'Written by tools/audit/extract_lit_texts.py --third from Project Gutenberg editions (GITenberg mirrors)\n'
              'and Standard Ebooks transcriptions, so the wording is the source\'s; only line wrapping,\n'
              'quotation marks, dashes, italic markers and footnote marks were changed. Do not retype these by hand.\n\n'
              'CREDITS records, for each text, its author, the year shown to students, where and when it\n'
              'was first published, the page where that date was checked, and the file it was taken from.\n'
              'United States public domain as of 2026: first published in 1930 or earlier.\n"""\n\nTEXTS = {\n')

def fetch(files):
    import urllib.request
    for name, url in files.items():
        if not os.path.exists(name):
            print('fetching', name); urllib.request.urlretrieve(url, name)

if __name__ == '__main__':
    if '--third' in sys.argv:
        fetch(FILES3); third_batch(); sys.exit()
    if '--fetch' in sys.argv: fetch(FILES2)
    if '--new' not in sys.argv: first_eighteen()
    second_batch()
