"""Bump each changed exam's content_version once relative to master, however many times the content has changed on this branch.

Bundles are built for the exams named as arguments, or for those with uncommitted changes in their
content folder, or, when there are none, for all of them (--all does the same).
"""
import json, re, subprocess, sys
from pathlib import Path
root = Path('.')
only = [a for a in sys.argv[1:] if a != '--all']
if not sys.argv[1:]:
    changed = subprocess.check_output(['git', 'status', '--porcelain', '--', 'content/exams'], text=True)
    only = sorted({line[3:].strip('"').split('/')[2] for line in changed.splitlines() if line.count('/') > 2})
for d in sorted((root / 'content/exams').iterdir()):
    lock = d / 'content.lock.json'
    if not lock.exists() or (only and d.name not in only):
        continue
    try:
        m = json.loads(subprocess.check_output(['git', 'show', f'master:{lock.as_posix()}'], stderr=subprocess.DEVNULL))
    except subprocess.CalledProcessError:
        continue
    cur = json.loads(lock.read_text())
    if cur['content_version'] != m['content_version']:
        lock.write_text(json.dumps(m, indent=2) + '\n')            # master's version and fingerprint: bump from there
        y = d / 'exam.yaml'
        y.write_text(re.sub(r'(?m)^content_version: ".*"$', f'content_version: "{m["content_version"]}"', y.read_text()))
        print('reset', d.name, cur['content_version'], '->', m['content_version'])
build = [sys.executable, 'tools/build_bundle.py', '--bump']
sys.exit(max(subprocess.call(build + extra) for extra in ([['--exam', e] for e in only] or [[]])))
