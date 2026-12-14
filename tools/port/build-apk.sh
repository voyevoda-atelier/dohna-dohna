#!/bin/zsh
# SPDX-License-Identifier: GPL-2.0-or-later
# build-apk.sh: builds the native libraries (arm64-v8a), then two debug APKs:
#   dohna-normal.apk: the app as it is installed;
#   dohna-test.apk:   the same, but the sound is written to
#                     /sdcard/DohnaDohna/_test_audio.raw (SDL's "disk" audio
#                     driver) instead of being played, to compare offline what
#                     the engine plays.
#
# Variables (defaults suit Homebrew on macOS):
#   JAVA_HOME, ANDROID_HOME (or ANDROID_SDK_ROOT), ANDROID_NDK_HOME (NDK 28),
#   HOMEBREW_PREFIX (where bison 3.x is looked for), OUT (APKs and logs,
#   default: tools/port/out, ignored by git).
set -e
S=${0:A:h:h:h}                                 # repository root
OUT=${OUT:-${0:A:h}/out}; mkdir -p $OUT
BREW=${HOMEBREW_PREFIX:-/opt/homebrew}
export JAVA_HOME=${JAVA_HOME:-$BREW/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home}
export ANDROID_HOME=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$BREW/share/android-commandlinetools}}
export ANDROID_SDK_ROOT=${ANDROID_SDK_ROOT:-$ANDROID_HOME}
export ANDROID_NDK_HOME=${ANDROID_NDK_HOME:-$ANDROID_HOME/ndk/28.0.13004108}
export PATH="$JAVA_HOME/bin:$BREW/opt/bison/bin:$PATH"   # macOS's own bison (2.3) is too old

# 1. Native code: build-shared-libs.sh the first time (configure, build,
#    licences), then a plain incremental build.
cd $S
if [ -f build/arm64-v8a/build.ninja ]; then
  ninja -C build/arm64-v8a install > $OUT/build-native.log 2>&1 || { tail -30 $OUT/build-native.log; exit 1; }
else
  ./build-shared-libs.sh > $OUT/build-native.log 2>&1 || { tail -30 $OUT/build-native.log; exit 1; }
fi

# 2. Normal APK
M=$S/project/app/src/main/AndroidManifest.xml
ORIG=$(mktemp); cp $M $ORIG
trap 'cp $ORIG $M; rm -f $ORIG' EXIT          # the manifest is always restored
cd $S/project
./gradlew --console=plain -q assembleDebug > $OUT/build-gradle.log 2>&1 || { tail -30 $OUT/build-gradle.log; exit 1; }
cp app/build/outputs/apk/debug/app-debug.apk $OUT/dohna-normal.apk

# 3. Test APK: sound recorded to a file
python3 - $M <<'PY'
import sys
p=sys.argv[1]; s=open(p).read()
a='<meta-data android:name="SDL_ENV.SDL_ANDROID_TRAP_BACK_BUTTON" android:value="1"/>'
add=a+'''
        <meta-data android:name="SDL_ENV.SDL_AUDIODRIVER" android:value="disk"/>
        <meta-data android:name="SDL_ENV.SDL_DISKAUDIOFILE" android:value="/sdcard/DohnaDohna/_test_audio.raw"/>'''
assert a in s; open(p,'w').write(s.replace(a,add))
PY
./gradlew --console=plain -q assembleDebug > $OUT/build-gradle-test.log 2>&1 || { tail -30 $OUT/build-gradle-test.log; exit 1; }
cp app/build/outputs/apk/debug/app-debug.apk $OUT/dohna-test.apk
echo "APKs ready: $OUT/dohna-normal.apk, $OUT/dohna-test.apk"
