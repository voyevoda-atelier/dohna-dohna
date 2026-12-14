# SPDX-License-Identifier: GPL-2.0-or-later
# common.sh: settings shared by the device scripts (load with source).
#   ADB_SERIAL     target adb device (default emulator-5554)
#   SHOTS          screenshot folder (default tools/port/shots, ignored by git)
#   SCREEN_WIDTH, SCREEN_HEIGHT  screen size in pixels (default 2448x1848,
#                  an emulator set up like the inner screen of a foldable phone)
# adb is looked for in PATH, then in $ANDROID_HOME/platform-tools.
if ! command -v adb >/dev/null 2>&1; then
  export PATH="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/opt/homebrew/share/android-commandlinetools}}/platform-tools:$PATH"
fi
E=${ADB_SERIAL:-emulator-5554}
C=${SHOTS:-${${(%):-%x}:A:h:h}/shots}; mkdir -p $C
SCREEN_WIDTH=${SCREEN_WIDTH:-2448}; SCREEN_HEIGHT=${SCREEN_HEIGHT:-1848}
EMU=${${(%):-%x}:A:h}                       # folder of the scripts
