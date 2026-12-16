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

