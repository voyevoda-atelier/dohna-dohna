#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# two-finger-swipe.sh <x> <y0> <y1> [steps]: vertical two-finger swipe (screen
# pixels) sent with sendevent; scrolls the game's lists on the emulator.
# TOUCH_DEV: the emulator's touch device (default /dev/input/event1).
source ${0:A:h}/common.sh
X=$1; Y0=$2; Y1=$3; N=${4:-12}
TMPF=$(mktemp)
python3 - $X $Y0 $Y1 $N $SCREEN_WIDTH $SCREEN_HEIGHT ${TOUCH_DEV:-/dev/input/event1} > $TMPF <<'PY'
import sys
x,y0,y1,n,W,H=map(int,sys.argv[1:7]); D=sys.argv[7]
sx=lambda v: v*32767//W; sy=lambda v: v*32767//H
EV=lambda t,c,v: print(f'sendevent {D} {t} {c} {v}')
# EV_ABS=3: SLOT=47, TRACKING_ID=57, POSX=53, POSY=54, PRESSURE=58; EV_KEY=1 BTN_TOUCH=330 ; SYN=0
for i in range(n+1):
    y=y0+(y1-y0)*i//n
    for s,dx in ((0,-150),(1,150)):
        EV(3,47,s)
        if i==0: EV(3,57,100+s)
        EV(3,53,sx(x+dx)); EV(3,54,sy(y)); EV(3,58,50)
    if i==0: EV(1,330,1)
    EV(0,0,0)
for s in (0,1): EV(3,47,s); EV(3,57,4294967295)
EV(1,330,0); EV(0,0,0)
PY
adb -s $E shell < $TMPF >/dev/null; rm -f $TMPF
