import json
P='/root/.claude/projects/-home-user/5fd5c305-a7f8-51cc-9643-42a30be190d6/subagents/agent-a92054febdf40837f.jsonl'
best=None
for line in open(P,encoding='utf-8'):
    if '1-5-great-compromise' not in line: continue
    d=json.loads(line)
    for c in (d.get('message') or {}).get('content') or []:
        if isinstance(c,dict) and c.get('type')=='tool_use':
            cmd=c['input'].get('command','')
            if 'topics_apgov.py <<' in cmd: best=cmd
a=best.index("<<'E'\n")+6; b=best.index("\nE\n",a)
open('/tmp/claude-0/s/724148469741/scratchpad/wt/gov/tools/content_gen/topics_apgov.py','w',encoding='utf-8').write(best[a:b]+"\n")
rest=best[b+3:]
a=rest.index("<<'E'\n")+6; b=rest.index("\nE\n",a)
open('/tmp/claude-0/s/724148469741/scratchpad/tmp-gov/tells.py','w',encoding='utf-8').write(rest[a:b]+"\n")
print(len(best))
