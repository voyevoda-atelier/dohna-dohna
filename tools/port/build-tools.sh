#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
# build-tools.sh: builds the small C tools (macOS or Linux host) against the
# libsys4 sources in this repository, without changing them.
# Binaries in tools/port/bin/ (ignored by git).
#
# Dependencies: a C compiler, zlib; for cg2png also libpng, libjpeg-turbo and
# libwebp (Homebrew: brew install libpng jpeg-turbo webp;
# Debian/Ubuntu: libpng-dev libturbojpeg0-dev libwebp-dev zlib1g-dev).
# CC, CFLAGS and LDFLAGS are used when set.
set -e
D=$(cd "$(dirname "$0")" && pwd)
L=$D/../../xsystem4/subprojects/libsys4
B=$D/bin; mkdir -p "$B"
CC=${CC:-cc}
INC="-I$L/include -I$L/src"
SYS=""
if [ "$(uname)" = Darwin ]; then SYS="-framework CoreFoundation"; fi
EXT_I=""; EXT_L=""
if command -v brew >/dev/null 2>&1; then
  for p in libpng jpeg-turbo webp; do
    pre=$(brew --prefix $p 2>/dev/null) || continue
    EXT_I="$EXT_I -I$pre/include"; EXT_L="$EXT_L -L$pre/lib"
  done
fi
src() { for f in "$@"; do printf '%s ' "$L/src/$f.c"; done; }
AIN="ain dasm instructions mt19937int string utfsjis buffer file system hashtable"

echo "afa_extract"
$CC -O1 -w $CFLAGS $INC -o "$B/afa_extract" "$D/afa/afa_extract.c" \
  $(src afa afa3 archive buffer string utfsjis hashtable file system) $LDFLAGS -lz $SYS
echo "ain_xref"
$CC -O1 -w $CFLAGS $INC -o "$B/ain_xref" "$D/ain/ain_xref.c" $(src $AIN) $LDFLAGS -lz $SYS
echo "ain_dis"
$CC -O1 -w $CFLAGS $INC -o "$B/ain_dis" "$D/ain/ain_dis.c" $(src $AIN) $LDFLAGS -lz $SYS
echo "ain_flow"
$CC -O2 -w $CFLAGS $INC -o "$B/ain_flow" "$D/ain/ain_flow.c" $(src $AIN) $LDFLAGS -lz $SYS
echo "cg2png"
$CC -O1 -w $CFLAGS $INC $EXT_I -o "$B/cg2png" "$D/cg/cg2png.c" \
  $(src cg ajp dcf jpeg pcf pms png qnt rou webp archive buffer string utfsjis system file hashtable afa afa3 ald flat alk aar) \
  $LDFLAGS $EXT_L -lpng -lturbojpeg -ljpeg -lwebp -lz $SYS
echo "Tools ready in $B"
