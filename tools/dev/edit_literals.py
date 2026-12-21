"""Replace a phrase inside Python string literals that may be split across lines."""
import re,sys,glob
def pat(old):
    parts=[re.escape(w) for w in old.split(' ')]
    return re.compile(r'(?: |\s?["\']\s*\n\s*["\'])'.join(parts))
def rep(old,new,files=None,count=1):
    files=files or sorted(glob.glob('tools/content_gen/passages*.py'))
    pt=pat(old); hits=[]
    for f in files:
        s=open(f).read()
        ms=list(pt.finditer(s))
        if ms: hits.append((f,s,ms))
    n=sum(len(m) for _,_,m in hits)
    assert n==count,(old[:50],n,[(f,len(m)) for f,_,m in hits])
    for f,s,ms in hits:
        for m in reversed(ms):
            q=re.search(r'["\']\s*\n\s*(["\'])',m.group(0))
            s=s[:m.start()]+new+s[m.end():]
        open(f,'w').write(s)
