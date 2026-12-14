#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Measures the lines of white text in a screenshot (PPM P6, as written by ffmpeg).
Usage: ppm_measure.py <img.ppm> x0 x1 y0 y1 [threshold]
Prints, for each horizontal band that contains white pixels, its y range and
the min/max x of the white pixels (image coordinates)."""
import sys
def load(path):
    d = open(path, 'rb').read()
    # header: P6\n<w> <h>\n255\n
    parts = []; i = 0
    while len(parts) < 4:
        while d[i:i+1].isspace(): i += 1
        j = i
        while not d[j:j+1].isspace(): j += 1
        parts.append(d[i:j]); i = j
    i += 1
    w, h = int(parts[1]), int(parts[2])
    return w, h, d[i:]
def main():
    path = sys.argv[1]; x0, x1, y0, y1 = map(int, sys.argv[2:6])
    thr = int(sys.argv[6]) if len(sys.argv) > 6 else 225
    w, h, px = load(path)
    rows = []
    for y in range(y0, y1):
        base = y * w * 3
        xs = [x for x in range(x0, x1)
              if px[base+3*x] > thr and px[base+3*x+1] > thr and px[base+3*x+2] > thr]
        rows.append((y, len(xs), min(xs) if xs else None, max(xs) if xs else None))
    band = None
    for y, n, a, b in rows + [(y1, 0, None, None)]:
        if n >= 2:
            if band is None: band = [y, y, a, b]
            else: band[1] = y; band[2] = min(band[2], a); band[3] = max(band[3], b)
        elif band is not None:
            print(f'y {band[0]}-{band[1]}  x {band[2]}-{band[3]}  width {band[3]-band[2]+1}')
            band = None
main()
