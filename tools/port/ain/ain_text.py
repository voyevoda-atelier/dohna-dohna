#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Extracts the messages (MSG1) and the strings (STR0) of a compressed System 4 .ain (AI2).
Usage: ain_text.py <file.ain> <output_folder>
Writes MSG1.txt and STR0.txt, one entry per line: index<TAB>Python repr."""
import sys, zlib, struct, os
src, out = sys.argv[1], sys.argv[2]
raw = open(src, 'rb').read()
assert raw[:3] == b'AI2'
buf = zlib.decompress(raw[16:])
os.makedirs(out, exist_ok=True)
TAGS = {b'MAIN', b'MSGF', b'HLL0', b'SWI0', b'GVER', b'SLBL', b'STR0', b'FNAM', b'OJMP', b'FNCT', b'DELG', b'OBJG', b'ENUM', b'MSG1', b'MSG0', b'GSET', b'STRT', b'GLOB', b'FUNC', b'CODE', b'VERS', b'KEYC', b'MAIN'}

def try_msg1(pos):
    n, uk = struct.unpack_from('<ii', buf, pos + 4)
    if not (0 < n < 2_000_000): return None
    i = pos + 12; msgs = []
    for _ in range(n):
        if i + 4 > len(buf): return None
        l = struct.unpack_from('<i', buf, i)[0]; i += 4
        if l < 0 or i + l > len(buf): return None
        b = bytes(((c - (k & 0xff) - 0x60) & 0xff) for k, c in enumerate(buf[i:i+l])); i += l
        msgs.append(b)
    if buf[i:i+4] not in TAGS and i != len(buf): return None
    return msgs

def try_str0(pos):
    n = struct.unpack_from('<i', buf, pos + 4)[0]
    if not (0 < n < 2_000_000): return None
    i = pos + 8; out = []
    for _ in range(n):
        j = buf.index(b'\0', i); out.append(buf[i:j]); i = j + 1
    if buf[i:i+4] not in TAGS and i != len(buf): return None
    return out

res = {}
for tag, fn in ((b'MSG1', try_msg1), (b'STR0', try_str0)):
    p = buf.find(tag)
    while p != -1:
        r = fn(p)
        if r is not None: res[tag] = r; break
        p = buf.find(tag, p + 1)
for tag, items in res.items():
    bad = 0
    with open(os.path.join(out, tag.decode() + '.txt'), 'w', encoding='utf-8') as f:
        for k, b in enumerate(items):
            try: s = b.decode('cp932')
            except UnicodeDecodeError: s = b.decode('cp932', 'replace'); bad += 1
            f.write(f'{k}\t{s!r}\n')
    print(tag.decode(), len(items), 'entries,', bad, 'not decodable as Shift-JIS')
