#!/usr/bin/env python3
"""Build draft/index.json (chapter list) from draft/src/*.txt.
The reader page reads draft/src/*.txt directly, so only index.json needs rebuilding.

Each source file is one chapter (or one part of a chapter). Sorted by file name.
First line:  # <label> | <title>      e.g.  # 22 | จุดบอด     or   # 15 (ต่อ) | ไฟดวงเดียว
Then the chapter text, same format as the app:
  "— ทิม —" line = narrator, blank-line separated paragraphs,
  a short block right after the narrator / a scene break = location line,
  "◇ ◇ ◇" or "***" = scene break.
To add a chapter: drop a new NN.txt (use a free number, e.g. 24.txt) and run  python3 draft/build.py
To fix a chapter: overwrite its txt file and run the same command.  Then commit + push.
"""
import json, re, glob, os, sys
here = os.path.dirname(os.path.abspath(__file__))

TIME = re.compile(r'เช้า|สาย|บ่าย|เย็น|ค่ำ|คืน|ดึก|โมง|ตี[หสอ]|เที่ยง|วัน(?:จันทร์|อังคาร|พุธ|พฤหัส|ศุกร์|เสาร์|อาทิตย์)|ทุ่ม|ครึ่ง|ฟ้าสาง')
PLACE = re.compile(r'^(ร้าน|บ้าน|ห้อง|โรงพยาบาล|ศูนย์|ถนน|ท่า|ลาน|ริม|ระเบียง|เคาน์เตอร์|อาคาร|ตลาด|ป่า|ใน|หน้า|หลัง|สภา|ทะเลสาบ|วิหาร|โรงอาหาร|บึง|ปีก|สถานี|โรงสี|ชายทะเล|ลู่|ทาง|บันได|ใต้|ซอย|รถ|ชั้น|เขต)')
VERB = re.compile(r'ฉัน|ผม|เรา|ไม่|มี|ยัง|ไป|มา|ตก|เปิด|ปิด|โทร|จอด|ลุก|ตื่น|ขับ|เป็น|คือ|ว่าง|นน|ทิม|นริส|ลุง|ป้า|คน|ได้|แล้ว|กิน|ทา|นั่ง|ยืน|เดิน|พูด|บอก')

PVERB = r'ฉัน|ผม|เรา|ไม่|มี|ยัง|ไป|มา|ตก|เปิด|ปิด|โทร|จอด|ลุก|ตื่น|ขับ|เป็น|คือ|ว่าง|นริส|ลุงเพียร|ได้|แล้ว|ออก|เจอ|เห็น'

def blind_loc(lines):
    s = ' '.join(lines)
    return len(lines) <= 3 and all(len(x) <= 48 for x in lines) and not any(c in s for c in '“”"') and not s.endswith(('?', '!', '…')) and not any(w in s for w in ('ฉัน', 'ผม', 'กู', 'มึง'))

def is_loc(lines):
    s = ' '.join(lines)
    if len(lines) > 3 or any(len(x) > 48 for x in lines): return False
    if any(c in s for c in '“”"') or s.endswith(('?', '!', '…')): return False
    if PLACE.match(s):
        return not re.search(PVERB, s.replace('ลองเชิง', '').replace('บ้านนน','บ้าน'))
    return bool(TIME.search(s)) and not VERB.search(s) and len(s) <= 30

def parse(text):
    out = []; prev = None
    for blk in re.split(r'\n\s*\n', text.strip()):
        lines = [x.strip() for x in blk.split('\n') if x.strip()]
        if not lines: continue
        s = ' '.join(lines)
        if len(lines) == 1 and re.fullmatch(r'— .+ —', s):
            out.append(['pov', s.strip('— ').strip()]); prev = 'pov'; continue
        if re.fullmatch(r'[◇\s*\-]+', s):
            out.append(['brk', '']); prev = 'brk'; continue
        if prev in ('pov', 'brk') and (is_loc(lines) or (prev == 'pov' and blind_loc(lines))):
            out.append(['loc', '\n'.join(lines)]); prev = 'loc'; continue
        for x in lines:
            out.append(['p', x.replace('**', '').replace('*', '')])
        prev = 'p'
    return out

def main():
    # เฉพาะไฟล์ที่ระบุใน PUBLIC.txt เท่านั้นที่เปิดสาธารณะได้ (repo นี้เป็นสาธารณะ)
    pub = set(x.strip() for x in open(os.path.join(here, 'PUBLIC.txt'), encoding='utf-8') if x.strip() and not x.startswith('#'))
    extra = sorted(set(os.path.basename(f) for f in glob.glob(os.path.join(here, 'src', '*.txt'))) - pub)
    if extra: sys.exit('ไฟล์เหล่านี้อยู่ใน draft/src แต่ยังไม่อยู่ใน draft/PUBLIC.txt (repo สาธารณะ ห้ามวางตัวบทที่ยังไม่อนุญาต): ' + ', '.join(extra))
    idx = []
    for n, f in enumerate(sorted(glob.glob(os.path.join(here, 'src', '*.txt')))):
        raw = open(f, encoding='utf-8').read().lstrip('\ufeff')
        head, _, body = raw.partition('\n')
        m = re.match(r'#\s*(.+?)\s*\|\s*(.+)', head)
        if not m: sys.exit('bad header in ' + f)
        b = parse(body)
        idx.append(dict(i=n, label=m.group(1), title=m.group(2), chars=sum(len(x[1]) for x in b), file=os.path.basename(f)))
    json.dump(idx, open(os.path.join(here, 'index.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(idx), 'chapters')

if __name__ == '__main__':
    main()
