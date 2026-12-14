#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# t.sh <name> [x y] [wait]: tap in "mini" coordinates (an image 700 px wide),
# then a screenshot, also reduced to 700 px ($SHOTS/<name>-mini.png; sips: macOS)
source ${0:A:h}/common.sh
if [ -n "$2" ]; then adb -s $E shell input tap $(python3 -c "print(round($2*$SCREEN_WIDTH/700), round($3*$SCREEN_WIDTH/700))"); fi
sleep ${4:-3}
adb -s $E exec-out screencap -p > $C/$1.png
sips -Z 700 $C/$1.png --out $C/$1-mini.png >/dev/null
echo $C/$1-mini.png
