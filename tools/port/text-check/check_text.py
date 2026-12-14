#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Offline check of Dohna Dohna's English text as the xsystem4 engine
(Android) will draw it.

Inputs (read-only):
  - flow.txt: output of ain_flow (MSG / CALLFUNC / S_PUSH in code order)
  - MSG1.txt, STR0.txt: index<TAB>Python repr (output of ain_text.py)
  - the game's .fnl font
Outputs: the folder given as last argument (TSV files + report.txt).

Usage: check_text.py <flow.txt> <MSG1.txt> <STR0.txt> <font.fnl> <output/> [calibration.tsv]

calibration.tsv (optional, make it yourself): one line per line of text
measured on a screenshot, "text<TAB>right edge of the ink in pixels of the
1280x720 game"; the report then compares these measurements with the model.
No game text is provided here.

Width model (calibrated on screenshots of the prologue, see the report):
font 0 of the .fnl, size 32 -> face 64 scaled by one half (xsystem4's
fnl_font_get_size rule), advance = .fnl width / 2, plus an effective spacing
of -1.26 px per character (fitted on 30 word starts, root mean square error
1.1 px; free scale factor fitted = 0.998).
Area: text starts at x = 360 (1280x720 game); inner yellow edge of the
window at x ~ 1011 (line 1), ~ 1024 (lines 2-3); NEXT mark from x ~ 986 at
the bottom of line 3.
"""
import ast, collections, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fnl_widths import fnl_widths, char_index, pick_size

flow_p, msg_p, str_p, fnl_p, out = sys.argv[1:6]
calib_p = sys.argv[6] if len(sys.argv) > 6 else None
os.makedirs(out, exist_ok=True)

def load_tab(p):
    d = {}
    for line in open(p, encoding='utf-8'):
        k, s = line.rstrip('\n').split('\t', 1)
        d[int(k)] = ast.literal_eval(s)
    return d
MSG = load_tab(msg_p)
STR = load_tab(str_p)

# ---------- width model ----------
fonts = fnl_widths(fnl_p)
SIZE, SP = 32, -1.26
fi, den = pick_size(fonts[0], SIZE)
FACE_H, WS = fonts[0][fi]
X0 = 360
LIM_NEXT, LIM_L1, LIM_L23, LIM_SCREEN = 986 - X0, 1011 - X0, 1024 - X0, 1280 - X0

def width(s, sp=SP):
    s = s.rstrip(' ')
    if not s: return 0.0
    w = 0.0
    for ch in s:
        g = WS[char_index(ch)]
        w += (g if g is not None else 0) / den
    return w + sp * (len(s) - 1)

# calibration check on measured lines (right edge of the ink, game pixels),
# read from the optional file: text<TAB>right_edge
CALIB = []
if calib_p:
    for line in open(calib_p, encoding='utf-8'):
        if line.strip() and not line.startswith('#'):
            t, x = line.rstrip('\n').rsplit('\t', 1)
            CALIB.append((t, float(x)))

# ---------- text boxes from the code flow ----------
ev = [l.split(' ', 2) for l in open(flow_p, encoding='utf-8').read().split('\n') if l]
boxes = []
cur = None
last_s = []
fn = None
def flush(reason):
    global cur
    if cur and cur['lines'] and any(cur['lines']):
        cur['fin'] = reason
        boxes.append(cur)
    cur = None
def new_box(speaker):
    return {'fn': fn, 'speaker': speaker, 'lines': [''], 'msgs': [[]], 'fin': None}
outside = []
for e in ev:
    t = e[0]
    if t == 'F':
        flush('end of function'); fn = int(e[1]); last_s = []
    elif t == 'S':
        last_s = (last_s + [int(e[1])])[-3:]
    elif t == 'C':
        name = e[2] if len(e) > 2 else ''
        if name == '○台詞':
            flush('new speaker without A')
            jp = STR.get(last_s[-2], '?') if len(last_s) >= 2 else '?'
            en = STR.get(last_s[-1], '?') if last_s else '?'
            cur = new_box((jp, en))
        elif name == '●ト書き':
            flush('narration without A')
            cur = new_box(None)
        elif name == 'R':
            if cur is None: cur = new_box('?')
            cur['lines'].append(''); cur['msgs'].append([])
        elif name == 'A':
            flush('A')
    elif t == 'M':
        k = int(e[1])
        if cur is None:
            cur = new_box('?'); outside.append(k)
        cur['lines'][-1] += MSG[k]; cur['msgs'][-1].append(k)

def bid(b):
    return b['msgs'][0][0] if b['msgs'][0] else next(m[0] for m in b['msgs'] if m)

# ---------- 1. overflows ----------
rows_over = []
widths = []
for b in boxes:
    for li, (s, ms) in enumerate(zip(b['lines'], b['msgs'])):
        if not ms: continue
        w = width(s)
        widths.append(w)
        lim = LIM_L1 if li == 0 else LIM_L23
        flags = []
        if w > LIM_SCREEN: flags.append('off screen')
        if w > lim: flags.append('past the frame')
        if li == 2 and w > LIM_NEXT: flags.append('under the NEXT mark')
        if li >= 3: flags.append(f'line {li+1} (beyond 3 lines)')
        if flags or w > 600:
            rows_over.append((w, ms[0], li + 1, len(b['lines']), b['speaker'][1] if b['speaker'] and b['speaker'] != '?' else ('narration' if b['speaker'] is None else '?'), ';'.join(flags) or 'close (>600 px)', s))
rows_over.sort(key=lambda r: -r[0])
with open(os.path.join(out, 'overflows.tsv'), 'w', encoding='utf-8') as f:
    f.write('width_px\tmsg\tline\tbox_lines\tspeaker\tfinding\ttext\n')
    for r in rows_over:
        f.write(f'{r[0]:.0f}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}\t{r[5]}\t{r[6]!r}\n')

big = [b for b in boxes if len([1 for m in b['msgs'] if m]) > 3 or len(b['lines']) > 3]
with open(os.path.join(out, 'boxes-over-3-lines.tsv'), 'w', encoding='utf-8') as f:
    f.write('msg\tlines\tspeaker\ttext\n')
    for b in big:
        sp = b['speaker'][1] if b['speaker'] and b['speaker'] != '?' else str(b['speaker'])
        f.write(f"{bid(b)}\t{len(b['lines'])}\t{sp}\t{' | '.join(b['lines'])!r}\n")

with open(os.path.join(out, 'boxes.tsv'), 'w', encoding='utf-8') as f:
    f.write('first_msg\tfunction\tspeaker_jp\tspeaker_en\tlines\tmax_width\tend\ttext\n')
    for b in boxes:
        jp, en = b['speaker'] if isinstance(b['speaker'], tuple) else ('', 'narration' if b['speaker'] is None else '?')
        wm = max(width(s) for s in b['lines'])
        f.write(f"{bid(b)}\t{b['fn']}\t{jp}\t{en}\t{len(b['lines'])}\t{wm:.0f}\t{b['fin']}\t{' | '.join(b['lines'])!r}\n")

# ---------- name plates ----------
names = collections.Counter(b['speaker'][1] for b in boxes if isinstance(b['speaker'], tuple))
# the name font is not calibrated: proportion of the name "Kirakira" (~131 px measured),
# usable plate ~ 600 px from x ~ 366
ref = width('Kirakira', 0)
name_rows = sorted(((width(n, 0) / ref * 131, n, c) for n, c in names.items()), reverse=True)
with open(os.path.join(out, 'names.tsv'), 'w', encoding='utf-8') as f:
    f.write('estimated_width_px\tname\toccurrences\n')
    for w, n, c in name_rows:
        f.write(f'{w:.0f}\t{n!r}\t{c}\n')

# ---------- 2. characters and typography (MSG1) ----------
JP = re.compile(r'[぀-ヿ㐀-鿿ｦ-ﾟ]')
FW = re.compile(r'[！-～]')
HWK = re.compile(r'[｡-ﾟ]')
MOJI = re.compile(r'(Ã.|â€|ï¿½|�|ãƒ|ã€)')
anom = []
def add(cat, k, s, note=''):
    anom.append((cat, k, note, s))
for k, s in sorted(MSG.items()):
    if not s: continue
    if MOJI.search(s): add('mojibake', k, s)
    if HWK.search(s): add('half-width katakana (likely mojibake)', k, s)
    if JP.search(s): add('untranslated Japanese', k, s)
    if FW.search(s): add('full-width ASCII', k, s, ''.join(sorted(set(FW.findall(s)))))
    if '　' in s: add('ideographic space', k, s)
    if any(ord(c) < 32 for c in s): add('control character', k, s)
    if '  ' in s.strip(' '): add('double space', k, s)
    if s.startswith(' '): add('leading space', k, s)
    if re.search(r'\s[,.!?;:](?!\.)', s): add('space before punctuation', k, s)
    if '${' in s or re.search(r'[<>{}\\$@|^`]', s): add('markup character', k, s)
    if re.search(r'[α-ωΑ-Ωа-яА-ЯёЁ]', s): add('Greek/Cyrillic (intended?)', k, s)
trail = sum(1 for s in MSG.values() if s.endswith(' '))
# quotes per box
for b in boxes:
    t = ''.join(b['lines'])
    n = t.count('"')
    if n % 2:
        add('odd number of quotes in the box', bid(b), ' | '.join(b['lines']), f'{n} "')
    # parentheses
    if t.count('(') != t.count(')'):
        add('unbalanced parentheses', bid(b), ' | '.join(b['lines']))
# ▼: where is it?
tri = collections.Counter()
for k, s in MSG.items():
    for m in re.finditer('▼', s):
        nxt = s[m.end():m.end()+1]
        tri['end of line' if not nxt.strip() else ('before "' if nxt == '"' else 'in the middle')] += 1
with open(os.path.join(out, 'anomalies-msg1.tsv'), 'w', encoding='utf-8') as f:
    f.write('category\tmsg\tnote\ttext\n')
    for a in anom:
        f.write(f'{a[0]}\t{a[1]}\t{a[2]}\t{a[3]!r}\n')
chars = collections.Counter(); ex = {}
for k, s in MSG.items():
    for c in s:
        if ord(c) > 126 or ord(c) < 32:
            chars[c] += 1; ex.setdefault(c, k)
with open(os.path.join(out, 'non-ascii-characters-msg1.tsv'), 'w', encoding='utf-8') as f:
    f.write('code\tchar\tname\twidth_px\toccurrences\texample_msg\n')
    for c, n in chars.most_common():
        f.write(f'U+{ord(c):04X}\t{c}\t{unicodedata.name(c, "?")}\t{width(c):.1f}\t{n}\t{ex[c]}\n')

# ---------- STR0: strings likely to be visible ----------
ASCIIW = re.compile(r'[A-Za-z]{3,}')
str_rows = []
visible = []
CODE = re.compile(r'\(nonnull\)|assert|%[dsfx]|::|[=;{}]|\w\.\w|\(\s*\)|\w\(|\.tjs|\.ex\b|\bnull\b|'
                  r'Failed|[Ee]rror|Debug|\bint\b|\bfloat\b|\bstring\b|^Scene/|/|\\n')
for k, s in sorted(STR.items()):
    if not s or CODE.search(s): continue
    words = re.findall(r"[A-Za-z][a-z']+", s)
    if len(words) < 2 or not any(w.islower() for w in words): continue
    visible.append((k, s))                 # English, probably visible
    notes = []
    if JP.search(s): notes.append('English and Japanese mixed')
    if FW.search(s): notes.append('full-width ASCII: ' + ''.join(sorted(set(FW.findall(s)))))
    if '\u3000' in s: notes.append('ideographic space')
    if HWK.search(s): notes.append('half-width katakana')
    if MOJI.search(s): notes.append('mojibake')
    if '  ' in s.strip(' '): notes.append('double space')
    if s != s.strip(' '): notes.append('leading/trailing space')
    if re.search(r' \|', s) or re.search(r'\| ', s): notes.append('space around |')
    if s.count('"') % 2: notes.append('odd number of quotes')
    if s.count('(') != s.count(')'): notes.append('unbalanced parentheses')
    if re.search(r'\s[,.!?;:](?!\.)', s): notes.append('space before punctuation')
    if any(len(seg) > 60 for seg in s.split('|')): notes.append('segment > 60 chars')
    if notes:
        str_rows.append((k, '; '.join(notes), s))
with open(os.path.join(out, 'str0-visible.tsv'), 'w', encoding='utf-8') as f:
    f.write('str\tmax_segment\ttext\n')
    for k, s in visible:
        f.write(f"{k}\t{max(len(x) for x in s.split('|'))}\t{s!r}\n")
with open(os.path.join(out, 'anomalies-str0.tsv'), 'w', encoding='utf-8') as f:
    f.write('str\tfinding\ttext\n')
    for k, n, s in str_rows:
        f.write(f'{k}\t{n}\t{s!r}\n')

# ---------- report ----------
cats = collections.Counter(a[0] for a in anom)
cat_str = collections.Counter(n for _, ns, _ in str_rows for n in [x.split(':')[0] for x in ns.split('; ')])
fins = collections.Counter(b['fin'] for b in boxes)
hist = collections.Counter(int(w // 50) * 50 for w in widths)
with open(os.path.join(out, 'report.txt'), 'w', encoding='utf-8') as f:
    p = lambda *a: print(*a, file=f)
    p(f'Model: font 0, size {SIZE} -> face {FACE_H}/{den}, spacing {SP} px; x0 = {X0}')
    p('Calibration (measured right edge vs predicted = x0 + width):' if CALIB else 'Calibration: no measurement file given')
    for s, m in CALIB:
        p(f'  {m:6.1f} vs {X0 + width(s):6.1f}  {s!r}')
    p(f'Limits (width from x0): NEXT {LIM_NEXT}, line 1 {LIM_L1}, lines 2-3 {LIM_L23}, screen {LIM_SCREEN}')
    p(f'Boxes: {len(boxes)}; ends: {dict(fins)}; MSG outside ○台詞/●ト書き: {len(outside)}')
    p(f'Lines measured: {len(widths)}; max width {max(widths):.0f} px; histogram (step 50): {dict(sorted(hist.items()))}')
    for th in (550, 600, LIM_NEXT, LIM_L1, LIM_L23, LIM_SCREEN):
        p(f'  lines > {th} px: {sum(1 for w in widths if w > th)}  (with spacing -1: {sum(1 for b in boxes for s, m in zip(b["lines"], b["msgs"]) if m and width(s, -1.0) > th)})')
    p(f'Boxes over 3 lines: {len(big)}')
    p(f'Messages ending with a space: {trail}')
    p(f'▼: {dict(tri)}')
    p('MSG1 anomalies: ' + ', '.join(f'{k} {v}' for k, v in cats.most_common()))
    p(f'STR0: {len(visible)} English strings probably visible')
    p('STR0 anomalies: ' + ', '.join(f'{k} {v}' for k, v in cat_str.most_common()))
    p(f'Distinct names: {len(names)}; widest (estimate): ' + ', '.join(f'{n!r} {w:.0f}px' for w, n, c in name_rows[:8]))
print(open(os.path.join(out, 'report.txt'), encoding='utf-8').read())
