#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# monitor.sh <file.csv> [interval_s] [device]: memory/CPU log of the game
# process (org.github.xsystem4.dohna:game) until Ctrl-C.
source ${0:A:h}/common.sh
OUT=$1; INT=${2:-20}; DEV=${3:-$E}; PKG=org.github.xsystem4.dohna
echo "time,pid,cpu_pct,rss_kb,pss_kb,native_kb,graphics_kb,gl_kb,threads,fd" > $OUT
prev=""; prevt=""
while true; do
  pid=$(adb -s $DEV shell pidof ${PKG}:game 2>/dev/null | tr -d '\r')
  if [ -n "$pid" ]; then
    st=$(adb -s $DEV shell cat /proc/$pid/stat 2>/dev/null | awk '{print $14+$15}')
    now=$(python3 -c 'import time;print(time.time())')
    cpu=""
    if [ -n "$prev" ] && [ "$prevpid" = "$pid" ]; then cpu=$(python3 -c "print(round(($st-$prev)/100/($now-$prevt)*100,1))"); fi
    prev=$st; prevt=$now; prevpid=$pid
    rss=$(adb -s $DEV shell grep VmRSS /proc/$pid/status | awk '{print $2}')
    thr=$(adb -s $DEV shell grep Threads /proc/$pid/status | awk '{print $2}')
    fd=$(adb -s $DEV shell run-as $PKG ls /proc/$pid/fd 2>/dev/null | wc -l | tr -d ' ')
    mi=$(adb -s $DEV shell dumpsys meminfo $pid 2>/dev/null)
    pss=$(echo "$mi" | awk '/TOTAL PSS:/{print $3; exit} /^ *TOTAL /{print $2; exit}')
    nat=$(echo "$mi" | awk '/Native Heap:/{print $3; exit}')
    gfx=$(echo "$mi" | awk '/Graphics:/{print $2; exit}')
    gl=$(echo "$mi" | awk '/GL mtrack/{print $3; exit}')
    echo "$(date +%H:%M:%S),$pid,$cpu,$rss,$pss,$nat,$gfx,$gl,$thr,$fd" >> $OUT
  fi
  sleep $INT
done
