"""Share of wrong options that are the right answer to a different question."""
import json, sys, collections, glob, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'content', '')
exams = sys.argv[1:] or sorted(os.path.basename(p).split('.')[0] for p in glob.glob(root + '*.bundle.json'))
for ex in exams:
    d = json.load(open(root + ex + '.bundle.json'))
    qs = d['questions'] if isinstance(d['questions'], list) else list(d['questions'].values())
    mc = [q for q in qs if q.get('question_type') == 'multiple_choice' or 'source-set' in q.get('tags', [])]
    right = collections.defaultdict(set)
    for q in mc:
        c = next(ch['text'] for ch in q['choices'] if ch['id'] == q['correct_choice'])
        right[c].add(q['prompt'])
    fam = collections.defaultdict(lambda: [0, 0, 0, 0])   # statements: wrong, borrowed; names: wrong, borrowed
    for q in mc:
        f = next((t[7:] for t in q['tags'] if t.startswith('family:')), '?')
        for ch in q['choices']:
            if ch['id'] == q['correct_choice']:
                continue
            stmt = len(ch['text'].split()) >= 7
            b = any(p != q['prompt'] for p in right.get(ch['text'], ()))
            fam[f][0 if stmt else 2] += 1
            fam[f][1 if stmt else 3] += b
    sw = sum(v[0] for v in fam.values()); sb = sum(v[1] for v in fam.values())
    nw = sum(v[2] for v in fam.values()); nb = sum(v[3] for v in fam.values())
    print(f"{ex:11s} mc={len(mc):6d} statement wrong={sw:6d} borrowed={sb/max(sw,1):.2f} | name wrong={nw:6d} borrowed={nb/max(nw,1):.2f}")
    if len(exams) <= 3:
        for f, v in sorted(fam.items(), key=lambda kv: -kv[1][1])[:25]:
            if v[1] or v[3]:
                print(f"    {f:34s} stmt {v[1]:5d}/{v[0]:5d}  name {v[3]:5d}/{v[2]:5d}")
