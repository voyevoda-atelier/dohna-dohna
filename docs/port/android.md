# Android

## Building

The app has only been built on macOS (Apple silicon); Linux should work (upstream
builds on Linux in its CI, which this fork removed) but was not tried here,
and Windows is not supported by the build scripts.

### What you need

- git;
- **JDK 17**, with `JAVA_HOME` pointing to it (Gradle runs on it);
- the **Android SDK** with the platform `android-34` and the build tools
  `34.0.0`, and the **NDK `28.0.13004108`**:

  ```sh
  sdkmanager "platforms;android-34" "build-tools;34.0.0" "ndk;28.0.13004108" "platform-tools"
  ```

- **CMake** (upstream asks for 3.21 or later; CMake 4.5.1 was used here, with
  one deprecation warning) and **ninja**;
- **flex** and **bison 3** or later: macOS's own `/usr/bin/bison` is 2.3, too
  old; put a newer one first in `PATH` (bison 3.8.2 was used);
- an Internet connection for the first build: the native build downloads
  the sources of SDL2, FreeType, libpng, libjpeg-turbo, libwebp, libogg,
  libvorbis, libffi, GNU libiconv and others, and Gradle downloads itself
  (8.14.3) and the Android build plugins.

On macOS with Homebrew, for example (not replayed on a clean machine):

```sh
brew install openjdk@17 bison ninja cmake android-commandlinetools
```

### Steps

Clone the repository with git rather than downloading a ZIP archive: the
build puts the git revision in the app's version name, which is empty
without git.

```sh
git clone <this repository> && cd <its folder>
export JAVA_HOME=/path/to/jdk-17
export ANDROID_HOME=/path/to/android/sdk ANDROID_SDK_ROOT=/path/to/android/sdk
export ANDROID_NDK_HOME=$ANDROID_HOME/ndk/28.0.13004108
export PATH="$JAVA_HOME/bin:/path/to/bison-3/bin:$PATH"

./build-shared-libs.sh                  # native libraries, arm64-v8a
cd project && ./gradlew --console=plain assembleDebug
# APK: project/app/build/outputs/apk/debug/app-debug.apk
```

Check the exit code of each command: `build-shared-libs.sh` stops at the
first error. Or use [`tools/port/build-apk.sh`](../../tools/port/README.md#the-android-app),
which sets these variables to Homebrew's paths when they are not set, runs
the same two steps (only an incremental `ninja` after the first time) and
writes `dohna-normal.apk` and `dohna-test.apk` (sound recorded to a file) to
`tools/port/out/`.

Measured from a fresh clone on the build machine: about 45 seconds for the
native build and 12 seconds for Gradle, with Gradle's own files and the
Android SDK already present; the native build folder takes about 380 MB and
the app build folder about 110 MB. The APK is about 22 MB. A first build on a
machine without Gradle's cache was not measured.

The debug APK is signed with the debug key of the machine that builds it.
Android refuses to update an installed app signed with another key: keep the
same machine (or the same debug key), or uninstall first. Uninstalling does
not touch the saves, which are in the game folder.

A release build (`assembleRelease`) expects upstream's signing setup
(`project/keystore.jks` and the `KEYSTORE_PASSWORD`, `KEY_ALIAS`,
`KEY_PASSWORD` variables); it was not used for this port.

After a build, `git status` shows an untracked `project/build/` folder
(Gradle's root build folder, not in upstream's `.gitignore`).

### Version and identity

| | |
|---|---|
| Application id | `org.github.xsystem4.dohna` |
| App name | doHna:doHna (upstream's) |
| Version | `1.0.8` plus the git revision, for example `1.0.8 (git 1234abc)` |
| ABI | `arm64-v8a` only |
| Android | 5.0 (API 21) or later per upstream; only Android 17 was tried |

## Where the app looks for the game

This is upstream's launcher, unchanged. On first launch it asks for file
access ("All files access" on Android 11 and later, which you grant in the
system settings). It then looks for a folder containing `AliceStart.ini` in:

- `/sdcard/<folder>` (for example `/sdcard/DohnaDohna/`, the place used in
  this project's tests),
- `/sdcard/Download/<folder>`,
- `/sdcard/xsystem4/<folder>`.

If the game is elsewhere, **Locate Game** (or a long press on the centre
icon of the start screen) opens Android's folder picker.

## Touch controls

Upstream's controls, except the Back key:

| Action | Gesture |
|---|---|
| Left click | tap |
| Right click | two-finger tap, or tap outside the game picture |
| Fast skip | touch and hold |
| Backlog, scroll wheel, lists | two-finger vertical swipe |
| Back (close a screen, cancel, hide the text window) | Android Back button or gesture ([changed in this fork](engine-changes.md#the-back-key-acts-as-a-right-click)) |

## Testing

- All the changes were tested on an **Android emulator** set up like the
  inner screen of the author's foldable phone: Android 17 (API 37),
  arm64, 2448×1848, 420 dpi, with the English download edition of the game.
  The scripts in [`tools/port/android/`](../../tools/port/README.md#the-tools)
  drive it (taps, screenshots, two-finger swipes, memory and CPU log).
- Sound was checked with the test APK, which records what the engine plays
  to `/sdcard/DohnaDohna/_test_audio.raw` instead of playing it (the
  emulator, run without a window, plays no sound); the recording was compared
  with the game's voice files.
- The game and the app were then installed on that **foldable phone**
  (Android 17, arm64). The author has played the game there since, but
  nothing was recorded from those sessions, so behaviour, load and
  temperature on a real device are **not verified**.

What was tested in the game itself is listed on the
[game's page](games/dohna-dohna.md#verified).
