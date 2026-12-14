#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# shot.sh <name> [x y] [wait]: optional tap (screen pixels), then a screenshot
# of the device in $SHOTS/<name>.png (+ a reduced <name>-small.png; sips: macOS)
source ${0:A:h}/common.sh
if [ -n "$2" ]; then adb -s $E shell input tap $2 $3; fi
sleep ${4:-3}
adb -s $E exec-out screencap -p > $C/$1.png
sips -Z $(( SCREEN_WIDTH / 2 )) $C/$1.png --out $C/$1-small.png >/dev/null
echo $C/$1-small.png
