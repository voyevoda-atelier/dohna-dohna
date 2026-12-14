#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# make-icon.sh <game folder> [work folder]: builds, from your own copy of the
# game, the launcher icon used during testing (the face of the character
# Kirakira from the title screen, on a yellow background) and puts it in
# project/app/src/main/res. The repository itself keeps upstream's icon:
# this script is the only way to get this one, and it contains no image.
#
# Needs the tools built by ../build-tools.sh (afa_extract, cg2png), ffmpeg
# and iconv. The work folder (default: tools/port/work, ignored by git) gets
# the two images extracted from dohnadohnaCG.afa; keep it out of any
# repository. Undo with: git checkout -- project/app/src/main/res
set -e
GAME=${1:?usage: make-icon.sh <game folder> [work folder]}
PORT=${0:A:h:h}; ROOT=${PORT:h:h}
W=${2:-$PORT/work}; mkdir -p $W
RES=$ROOT/project/app/src/main/res
F(){ ffmpeg -v error -y "$@"; }
sjis(){ printf '%s' "$1" | iconv -f UTF-8 -t SHIFT_JIS; }

# 1. The two title-screen images, from the game's CG archive
FACE='システム／タイトル／キャラ／キラキラ'; BURST='システム／タイトル／背景Ａ'
$PORT/bin/afa_extract "$GAME/dohnadohnaCG.afa" $W/raw "$(sjis $FACE)" "$(sjis $BURST)"
$PORT/bin/cg2png "$W/raw/$FACE.qnt" $W/face.png
$PORT/bin/cg2png "$W/raw/$BURST.qnt" $W/burst.png

# 2. Composition, 432 px adaptive layers (visible area 288 px)
F -f lavfi -i "color=0xFFE600:s=432x432" -i $W/burst.png -filter_complex "[1]format=rgba,scale=432:432,colorchannelmixer=aa=0.45[b];[0][b]overlay,format=rgb24" -frames:v 1 $W/background.png
F -i $W/face.png -i $W/background.png -filter_complex "[0]format=rgba,crop=250:250:95:8,scale=300:300:flags=lanczos[k];[1][k]overlay=66:66,format=rgb24" -frames:v 1 $W/icon.png
# preview: the visible area with a rounded square mask, for the legacy icons
F -i $W/icon.png -vf "crop=288:288:72:72,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte(pow(max(abs(X-143.5)-56,0),2)+pow(max(abs(Y-143.5)-56,0),2),88*88),255,0)'" $W/preview.png

# 3. Into the app's resources. Adaptive foreground = the whole opaque
#    composition (no edge shows even if the launcher shifts the layers);
#    adaptive background = plain yellow; legacy icons (Android < 8) from the
#    preview, one size per density.
F -i $W/icon.png -vf format=rgba $RES/drawable-nodpi/ic_launcher_foreground.png
cat > $RES/drawable/ic_launcher_background.xml <<'XML'
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <solid android:color="#FFE600" />
</shape>
XML
for d in mdpi:48 hdpi:72 xhdpi:96 xxhdpi:144 xxxhdpi:192; do
  F -i $W/preview.png -vf "scale=${d#*:}:${d#*:}:flags=lanczos" $RES/mipmap-${d%%:*}/ic_launcher.png
done
echo "icon written to $RES"
