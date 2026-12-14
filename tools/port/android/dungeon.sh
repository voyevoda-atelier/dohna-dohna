#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# dungeon.sh <steps>: moves forward in the dungeon (the square straight ahead),
# plays the battles, takes a screenshot at each step. "Mini" coordinates of
# t.sh, calibrated on a 2448x1848 screen.
source ${0:A:h}/common.sh
T=$EMU/t.sh; BMP=$(mktemp).bmp
pix(){ # colour of a point (700 px coordinates) of x-mini.png
  sips -s format bmp $C/x-mini.png --out $BMP >/dev/null 2>&1
  python3 -I - $BMP $1 $2 <<'PY'
import sys,struct
b=open(sys.argv[1],'rb').read(); off=struct.unpack_from('<I',b,10)[0]; w,h=struct.unpack_from('<ii',b,18); bpp=struct.unpack_from('<H',b,28)[0]//8
x,y=int(sys.argv[2]),int(sys.argv[3]); row=(w*bpp+3)//4*4
yy=(h-1-y) if h>0 else y; p=off+yy*row+x*bpp
print(b[p+2],b[p+1],b[p])
PY
}
for s in $(seq 1 $1); do
  $T x 465 262 8 >/dev/null
  for k in $(seq 1 40); do
    $T x "" "" 1 >/dev/null; read r g bl <<< "$(pix 300 420)"
    if [ $g -gt 180 ] && [ $r -gt 150 ] && [ $bl -lt 120 ]; then   # green floor of a battle
      $T x 330 198 1 >/dev/null; $T x 330 198 1 >/dev/null; $T x 330 198 1 >/dev/null
      $T x 210 307 4 >/dev/null; $T x 210 336 4 >/dev/null
    else
      break
    fi
  done
  $T x 646 437 2 >/dev/null   # closes a tutorial if one is shown (Okay!)
  cp $C/x.png $C/dungeon-$s.png; sips -Z 500 $C/x.png --out $C/dungeon-$s-500.png >/dev/null
  echo "step $s: $(pix 300 420)"
done
rm -f $BMP
