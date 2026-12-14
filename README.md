# Dohna Dohna on phones

Play **Dohna Dohna ~ Let's Do Bad Things Together** (AliceSoft; English
edition by Shiravune) on an Android phone, using **your own copy of the
game**. No APK and no game file is provided, and none will be sent on
request.

**Platforms:** Android today (tested on an emulator set up like a foldable
phone; the author also plays it on that phone, outside the recorded
tests). iOS: not done.

> **Unofficial fan project, not affiliated with or endorsed by AliceSoft or
> Shiravune.** The game is for adults (18+). This repository contains no
> file of the game and links to none: no archive, script, sound or movie.
> Those come from the copy of the game you own. It does contain two pictures
> of the game, both inherited from upstream: the **app icon**, which is the
> icon of the game's Windows executable (`dohnadohna_eng.exe`), and the
> **launcher's background** (`images.jpg`), the game's key art with its
> logo (where upstream took it from is not established). They belong to
> AliceSoft and will be replaced if the rights holders ask (see
> [decisions](docs/port/decisions.md#launcher-icon-kept-from-upstream)).
> The code and the tools also quote a few identifiers from the game's
> scripts and archives (an event name, a flag name, function and image
> names), but no dialogue.

**Licences, plainly.** This repository is a GitHub fork of
[scese250/xsystem4-android-dohnadohna](https://github.com/scese250/xsystem4-android-dohnadohna).
Its Android app code (`project/` apart from SDL's Java glue, and the build
scripts at the root), written by
kichikuou and taken over by scese250, carries **no licence at all**: neither
upstream repository has a licence file or licence headers for it. The engine
(xsystem4) and its file library (libsys4) are under the GNU GPL version 2 or
later, and so are this fork's changes to them and its tools (see
[Credits and licences](#credits-and-licences)).

*Dohna Dohna* mixes a visual novel with a management game and turn-based
battles in 3D dungeons ([VNDB v27519](https://vndb.org/v27519)). Its PC
edition runs on Windows; this project runs the PC files you already own on
a phone, unchanged.

**Buying the game.** The official English edition is published by
Shiravune (2021); its releases and the shops that sell them are listed on
the game's [VNDB page](https://vndb.org/v27519). This port expects the files
of the English **download** edition for Windows and was not tried with any
other edition.

Under the hood it is a fork of
[scese250/xsystem4-android-dohnadohna](https://github.com/scese250/xsystem4-android-dohnadohna),
the Android build of [xsystem4](https://github.com/nunuhara/xsystem4) (the
open-source System 4 engine by Nunuhara Cabbage) with AIN v14 support by
USADA-KARROT and the Android app by kichikuou; the work is documented in
[`docs/port/`](docs/port/README.md).

## Getting started

There is no ready-made APK: you build the app once, then copy your own game
folder to the phone. In short:

1. Build the app (`./build-shared-libs.sh`, then `./gradlew assembleDebug`
   in `project/`).
2. Install it with `adb install`.
3. Copy the folder where the game is installed on Windows (the one with
   `AliceStart.ini`) to `/sdcard/DohnaDohna/` on your phone.
4. Open the app, grant file access when asked, and tap **Start Game**.

The step-by-step guide, with the file list and a troubleshooting table, is
[`docs/port/getting-started.md`](docs/port/getting-started.md).

## Contents

- [Getting started](#getting-started)
- [The game](#the-game)
- [What you need to provide](#what-you-need-to-provide)
- [Building (Android)](#building-android)
- [What this fork changes](#what-this-fork-changes)
- [Tools](#tools)
- [Known limitations](#known-limitations)
- [Requests and feedback](#requests-and-feedback)
- [Credits and licences](#credits-and-licences)
- [Upstream documentation](#upstream-documentation)

## The game

| Game | Android package | Android data folder | Status |
|---|---|---|---|
| Dohna Dohna ~ Let's Do Bad Things Together, English edition (Shiravune, download version) | `org.github.xsystem4.dohna` | `/sdcard/DohnaDohna/` | Tested on an emulator up to day 4: story, hideout, "Hustling", city map, 3D dungeons, battles, menus, saves, collections, voices. "Matching" phase not reached. Played on a phone by the author, without recorded checks |

Tested on an Android 17 arm64 emulator set up like the inner screen of a
foldable phone (2448×1848, 420 dpi); the app and the game were then
installed on that phone, where the author has played since; nothing was
recorded from those sessions. Details:
[the game's page](docs/port/games/dohna-dohna.md#verified).

## What you need to provide

Your own, legally obtained copy of the game: the whole folder installed on
Windows by the English download edition (`AliceStart.ini`,
`dohnadohna.ain`, the `.afa` archives, `dohnadohnaFont.fnl`, `Data/`,
`Movie/`…; 148 files, about 3.25 GB in the copy tested), copied to
`/sdcard/DohnaDohna/`. The app also finds it in `/sdcard/Download/<folder>`
or `/sdcard/xsystem4/<folder>`, or wherever you point **Locate Game**. It
asks for all-files access on first launch.

Saves go to `SaveData/` in the same folder, so they survive reinstalling the
app. Details: [the game's page](docs/port/games/dohna-dohna.md).

## Building (Android)

The app has only been built on macOS (Apple silicon); Linux was not tried. You
need git, JDK 17, the Android SDK (platform 34, build tools 34.0.0) with NDK
`28.0.13004108`, CMake, ninja, flex, bison 3 or later (macOS's own `bison`
is 2.3, too old) and an Internet connection for the first build, which
downloads the sources of the native libraries. The exact steps are in
[`docs/port/android.md`](docs/port/android.md#building); in short:

```sh
git clone <this repository> && cd <its folder>
export JAVA_HOME=/path/to/jdk-17 ANDROID_HOME=/path/to/android/sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME ANDROID_NDK_HOME=$ANDROID_HOME/ndk/28.0.13004108
export PATH="$JAVA_HOME/bin:/path/to/bison-3/bin:$PATH"
./build-shared-libs.sh
cd project && ./gradlew --console=plain assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

[`tools/port/build-apk.sh`](tools/port/README.md#the-android-app) does the
same with Homebrew's paths as defaults.

## What this fork changes

Six engine commits on top of upstream `31a34f0` (v1.0.0), one chapter each
in [`docs/port/engine-changes.md`](docs/port/engine-changes.md). The fork's
other commits remove upstream's CI workflow and upstream's research records
(`xsystem4/docs/checkpoints/`, not used by the build), and add the tools,
this README and the documentation.

- **The story no longer stalls**: `String.ToInt` and `String.ToFloat` read
  Shift-JIS full-width digits as the original engine does. Without this, the
  first story event was replayed every day and the hunting phase never
  opened.
- **The configuration opens**: `VSFile` looks for its files in the save
  folder.
- **Small interface texts are no longer squeezed**: `.fnl` font cells
  include the font's boldness and round to whole pixels, as in the original.
- **The Back key acts as a right click**, the game's own "back".
- **libsys4**: `number_zen2han` ends the string it converts.
- **Application id** `org.github.xsystem4.dohna`, to install next to an
  upstream build.

## Tools

[`tools/port/`](tools/port/README.md), C (built against the libsys4 sources
of this repository), Python 3 and zsh, no game files and no keys: `.afa`
archive and image readers, an `.ain` disassembler and cross-reference tool,
text extraction and an offline check of the English text as the engine
draws it, emulator scripts, and the builder of the launcher icon used during
testing, which reads its images from your own copy.

## Known limitations

- The picture stays 16:9, with black bars on a 4:3 screen.
- Lists scroll with two fingers (one finger drags sliders and items).
- The opening movie was not watched to the end; the "Matching" phase and
  everything after day 4 were not reached.
- Sound, load and temperature on a real phone were not measured: the
  recorded testing was done on an emulator. The author has played the game
  on the phone, without notes.
- Saves made with a build that lacks the story fix keep replaying the first
  event: start a new game.
- Only the English download edition and the `arm64-v8a` ABI were tried.

## Requests and feedback

This is a hobby project, done in spare time, with no promise of support.

- **Something does not work**: open an issue and say which edition of the
  game you have, your phone and Android version, and what you see.
- **Another platform** (iOS, or a desktop build): open an issue. The engine
  is cross-platform, and other targets can be looked at if there is
  interest.
- **Another visual novel** you would like to play on a phone: requests are
  welcome as issues too. Whether it is feasible depends on the game's
  engine.
- **Rights holders**: to have something removed from this repository (for
  example the app icon or the launcher's background inherited from
  upstream), open an issue saying what and why; it will be handled
  promptly.

Please do not post game files, download links or keys in issues. This
project provides no APK and no game file, and will not send any on request.

## Credits and licences

- [xsystem4](https://github.com/nunuhara/xsystem4) and
  [libsys4](https://github.com/nunuhara/libsys4): Nunuhara Cabbage and
  contributors, GNU General Public License version 2 or later
  ([`xsystem4/COPYING`](xsystem4/COPYING),
  [`xsystem4/subprojects/libsys4/COPYING`](xsystem4/subprojects/libsys4/COPYING)).
- AIN v14 support: [USADA-KARROT/xsystem4](https://github.com/USADA-KARROT/xsystem4)
  and [USADA-KARROT/libsys4](https://github.com/USADA-KARROT/libsys4), under
  the same licence.
- Android app: [kichikuou/xsystem4-android](https://github.com/kichikuou/xsystem4-android)
  by kichikuou, adapted to Dohna Dohna by
  [scese250](https://github.com/scese250/xsystem4-android-dohnadohna).
  **No licence**: neither repository has a licence file, and the app code
  (`project/` apart from SDL's glue, the root `CMakeLists.txt`,
  `build-shared-libs.sh`, `collect-licenses.sh`, the resources) has no
  licence notice. Without a licence, its authors keep all rights. This
  repository is a GitHub fork of scese250's, so it holds that code only as
  GitHub's terms let users fork public repositories; it grants no licence
  on it, because it has none to grant
  ([decisions](docs/port/decisions.md#a-github-fork-of-an-unlicensed-frontend)).
- SDL's Java glue (`project/app/src/main/java/org/libsdl/app/`): SDL2, zlib
  licence. Libraries downloaded at build time (SDL2, FreeType, cglm, GNU
  libiconv, libffi, libsndfile, libogg, libvorbis, libpng, libjpeg-turbo,
  libwebp) keep their own licences, which `collect-licenses.sh` copies into
  the app. Fonts in `xsystem4/fonts/`: VL Gothic and HanaMinA, with their
  licence files.
- This fork's changes to xsystem4 and libsys4 are under the GNU General
  Public License version 2 or later, like the files they modify; its new
  files (the tools and the documentation) are under the same licence, and
  each tool source says so in an `SPDX-License-Identifier` line. Its
  one-line change to `project/app/build.gradle`, a file without a licence,
  is offered under whatever terms upstream gives that file; the author
  claims nothing on it.
- *Dohna Dohna ~ Let's Do Bad Things Together* is a work of AliceSoft,
  published in English by Shiravune. Its name and logo are trademarks of
  their owners; they are named here only to identify the game this port
  runs. The app icon (the icon of the game's executable) and the launcher's
  background (the game's key art), inherited from upstream, belong to
  AliceSoft.
- This is a personal hobby project. Its author chose what to port, provided
  the game and made the decisions recorded in
  [`docs/port/decisions.md`](docs/port/decisions.md); the checks listed in
  these pages were made on an Android emulator set up like the author's
  phone, on which the app and the game were then installed and where the
  author has played since. An AI assistant
  did much of the investigation and wrote most of the engine changes, the
  tools and the documentation, under the author's direction.

## Upstream documentation

This repository is a fork and keeps upstream's code. For the Android app and
the AIN v14 engine work, see
[upstream's README](https://github.com/scese250/xsystem4-android-dohnadohna/blob/31a34f0/README.md)
at the commit this fork starts from (its "Download" section points to
upstream's prebuilt APKs, which are upstream's, not this project's), and the
READMEs of [xsystem4](https://github.com/nunuhara/xsystem4) and
[kichikuou/xsystem4-android](https://github.com/kichikuou/xsystem4-android).
Upstream's README is not reproduced here. The engine's own README,
[`xsystem4/README.md`](xsystem4/README.md), in English with a short banner
in Chinese, is kept as upstream has it; its links to `docs/checkpoints/` lead to files removed from
this tree, which remain in upstream's history.
