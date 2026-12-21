"""Bump each changed exam's content_version once relative to master, however many times the content has changed on this branch."""
import json, re, subprocess, sys
from pathlib import Path
root = Path('.')
for d in sorted((root / 'content/exams').iterdir()):
    lock = d / 'content.lock.json'
    if not lock.exists():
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
sys.exit(subprocess.call([sys.executable, 'tools/build_bundle.py', '--bump']))
