#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Checks that every character of the messages has a glyph in every font of the .fnl.
Usage: fnl_coverage.py <font.fnl> <MSG1.txt>"""
import sys, struct, ast, collections
fnl, msgs = sys.argv[1], sys.argv[2]
f = open(fnl, 'rb'); hdr = f.read(16)
assert hdr[:4] == b'FNA\0'
uk, size, isz = struct.unpack_from('<III', hdr, 4)
idx = f.read(isz); p = 0
def u32():
    global p; v = struct.unpack_from('<I', idx, p)[0]; p += 4; return v
fonts = []
for _ in range(u32()):
    faces = []
    for _ in range(u32()):
        h, _uk, n = u32(), u32(), u32()
        gl = []
        for _ in range(n):
            w, pos, cs = struct.unpack_from('<HII', idx, p); p += 10; gl.append(pos)
        faces.append((h, gl))
    fonts.append(faces)
print(len(fonts), 'fonts:', [[h for h, _ in fa] for fa in fonts])
def index(code):
    if code < 0x20: return 0
    if code < 0x7f: return code - 0x20
    if code < 0xa1: return 0
    if code < 0xe0: return code - 0x42
    fst, snd = code >> 8, code & 0xff
    if snd < 0x40 or snd == 0x7f or snd > 0xfc: return 0
    si = snd - (0x40 + (1 if snd > 0x7f else 0))
    if fst < 0x81: return 0
    if fst < 0xa0: fi = fst - 0x81
    elif fst < 0xe0: return 0
    elif fst < 0xfd: fi = fst - 0xe0 + 31
    else: return 0
    return 158 + fi * 188 + si
chars = collections.Counter()
for line in open(msgs, encoding='utf-8'):
    s = ast.literal_eval(line.rstrip('\n').split('\t', 1)[1])
    chars.update(s)
missing = collections.defaultdict(list)
for ch in sorted(chars):
    if ch in '\n\r\t': continue
    b = ch.encode('cp932'); code = b[0] if len(b) == 1 else (b[0] << 8) | b[1]
    i = index(code)
    for fi, faces in enumerate(fonts):
        for h, gl in faces:
            if i == 0 and ch != ' ' or i >= len(gl) or not gl[i]:
                missing[ch].append((fi, h))
print(len(chars), 'distinct characters in the messages')
if not missing: print('All present in every size of every font.')
for ch, l in missing.items():
    print(f'  missing U+{ord(ch):04X} {ch!r} (x{chars[ch]}) in fonts', sorted(set(fi for fi, _ in l)), 'sizes', len(l))
