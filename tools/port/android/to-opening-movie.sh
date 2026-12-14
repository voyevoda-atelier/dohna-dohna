#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# to-opening-movie.sh: from the title screen, loads the manual save of day 2 and
# goes to the dungeon event that comes before the opening movie. A sequence of
# taps specific to one test playthrough ("mini" coordinates of t.sh, 2448x1848
# screen).
source ${0:A:h}/common.sh
T=$EMU/t.sh; DD=$EMU/two-finger-swipe.sh
snap(){ cp $C/x.png $C/vf-$1.png; sips -Z 400 $C/x.png --out $C/vf-$1-400.png >/dev/null; }
combat(){ for i in $(seq 1 $1); do $T x 330 198 1 >/dev/null; $T x 330 198 1 >/dev/null; $T x 330 198 1 >/dev/null; $T x 210 307 4 >/dev/null; $T x 210 336 4 >/dev/null; $T x 646 437 1 >/dev/null; done; }
$T x 115 180 4 >/dev/null; snap 0-load
$DD 640 1250 950 >/dev/null 2>&1
$DD 640 600 680 3 >/dev/null 2>&1
$T x 210 100 4 >/dev/null; $T x 349 323 10 >/dev/null; snap 1-base
$T x 645 437 4 >/dev/null; $T x 455 290 10 >/dev/null; $T x 476 228 6 >/dev/null; $T x 350 343 12 >/dev/null
adb -s $E shell input swipe 1224 1000 1224 1000 15000; $T x 646 437 3 >/dev/null; snap 2-dungeon
$T x 466 263 8 >/dev/null; snap 3-square1
$T x 463 202 10 >/dev/null; $T x 646 437 4 >/dev/null; combat 12; snap 4-after-battle
$T x 465 262 8 >/dev/null; snap 5-meeting
