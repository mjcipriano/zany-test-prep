import sys,re; sys.path.insert(0,'.')
from tools.content_gen import passages as p
NUM=r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half|third|quarter|twice|double|percent|century|centuries|first|oldest|largest|only)\b"
def claims(text):
    sents=re.split(r'(?<=[.!?])\s+',text.replace('\n',' '))
    out=[]
    for s in sents:
        body=s[1:]
        if re.search(r'\d',s) or re.search(r'[A-Z][a-z]+',body) or re.search(NUM,s,re.I):
            out.append(s.strip())
    return ' '.join(out)
lst=getattr(p,sys.argv[1]); a,b=int(sys.argv[2]),int(sys.argv[3])
skip=set(int(x) for x in sys.argv[4].split(',')) if len(sys.argv)>4 and sys.argv[4] else set()
for i in range(a,min(b,len(lst))):
    if i in skip: continue
    print(f"#{i} {lst[i]['title']}: {claims(lst[i]['text'])}\n")
