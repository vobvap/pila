#!/usr/bin/env python3
"""List chapters the author edited on the website (commit message starts with "เอล์มแก้ในเว็บ")
that have not been synced back into the app yet.

  python3 draft/web_edits.py          show unsynced web edits (and separate-copy files in draft/elm/)
  python3 draft/web_edits.py --mark   after you copied them into the app: write HEAD sha to draft/synced.txt (then commit+push it)

Needs a clone with enough history (git fetch --depth=200 origin main).
"""
import subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
def git(*a): return subprocess.run(['git', '-C', root, *a], capture_output=True, text=True).stdout
synced = open(os.path.join(here, 'synced.txt')).read().strip() if os.path.exists(os.path.join(here, 'synced.txt')) else ''
if '--mark' in sys.argv:
    open(os.path.join(here, 'synced.txt'), 'w').write(git('rev-parse', 'HEAD').strip() + '\n'); print('marked'); sys.exit()
rng = (synced + '..HEAD') if synced else 'HEAD'
log = git('log', rng, '--grep=^เอล์มแก้ในเว็บ', '--format=%h|%ci|%s', '--', 'draft/src', 'draft/elm')
print(log.strip() or 'ไม่มีการแก้จากเว็บที่ยังไม่ได้ซิงก์')
if os.path.isdir(os.path.join(here, 'elm')): print('ไฟล์ฉบับแยก (ชนกับการอัปใหม่):', sorted(os.listdir(os.path.join(here, 'elm'))))
