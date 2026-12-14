#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Glyph widths of an AliceSoft .fnl font: importable module.
fnl_widths(path) -> list of fonts, each a list of (height, [widths])."""
import struct
def fnl_widths(path):
    f = open(path, 'rb'); hdr = f.read(16)
    assert hdr[:4] == b'FNA\0'
    uk, size, isz = struct.unpack_from('<III', hdr, 4)
    idx = f.read(isz); p = 0
    def u32():
        nonlocal p; v = struct.unpack_from('<I', idx, p)[0]; p += 4; return v
    fonts = []
    for _ in range(u32()):
        faces = []
        for _ in range(u32()):
            h, _uk, n = u32(), u32(), u32()
            ws = []
            for _ in range(n):
                w, pos, cs = struct.unpack_from('<HII', idx, p); p += 10
                ws.append(w if pos else None)
            faces.append((h, ws))
        fonts.append(faces)
    return fonts
def sjis_index(code):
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
def char_index(ch):
    b = ch.encode('cp932'); code = b[0] if len(b) == 1 else (b[0] << 8) | b[1]
    return sjis_index(code)
def pick_size(faces, size):
    """Same choice as xsystem4's fnl_font_get_size: the closest of
    height/n (n = 1..12), the first one on a tie."""
    best = None; bd = 9999
    for fi, (h, ws) in enumerate(faces):
        for n in range(1, 13):
            d = abs(h / n - size)
            if d < bd: bd = d; best = (fi, n)
    return best
