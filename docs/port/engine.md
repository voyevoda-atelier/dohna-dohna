# The engine: System 4 and xsystem4

## System 4

System 4 is the engine of AliceSoft's Windows games.
A game is made of:

- an `.ain` file: the compiled game scripts, bytecode for the System 4
  virtual machine. Its format has versions; Dohna Dohna uses **AIN v14**;
- HLL libraries: native functions the scripts call (strings, files, text
  drawing, sound, the "parts" interface engine…), implemented in the
  game's executable and DLLs;
- `.afa` archives holding images (AliceSoft formats such as `qnt`, `pcf`,
  `ajp`, `dcf`), sounds, voices and the parts data;
- `.fnl` bitmap fonts, and movies.

The scripts are portable: an engine that implements the virtual machine and
the HLL libraries can run the files the player already owns, unchanged.

## xsystem4 and where this fork comes from

- [**xsystem4**](https://github.com/nunuhara/xsystem4) and
  [**libsys4**](https://github.com/nunuhara/libsys4), by Nunuhara Cabbage:
  an open-source reimplementation of System 4 (libsys4 reads the file
  formats), under GPL-2.0-or-later. At the time of this port, the games
  after *Rance X* and their newer AIN versions were not supported by it.
- [**xsystem4-android**](https://github.com/kichikuou/xsystem4-android), by
  kichikuou: the Android app around xsystem4 (launcher, SDL2 and NDK
  integration, CMake and Gradle build).
- [**USADA-KARROT/xsystem4**](https://github.com/USADA-KARROT/xsystem4)
  (branch `wip/post-checkpoint-2026-07-06`) and
  [**USADA-KARROT/libsys4**](https://github.com/USADA-KARROT/libsys4)
  (`cn-on-upstream`): AIN v14 support (virtual machine, parts engine v14,
  `.pactex`, HLL libraries, sound), with reverse-engineering work on Dohna
  Dohna.
- [**scese250/xsystem4-android-dohnadohna**](https://github.com/scese250/xsystem4-android-dohnadohna)
  v1.0.0 (2026-11-21): the combination of the two, with Android fixes
  (OpenGL ES 3, arm64, Shift-JIS and GBK encodings, video and audio, touch
  input) and a launcher styled for the game. Its author developed it mostly
  on the Chinese edition of the game, compared with the English one, and
  described it as playable at the start.

This repository is a GitHub fork of that last one, from commit `31a34f0`.
Its history keeps all of upstream's commits, unchanged. The engine and libsys4
are copied in the tree (`xsystem4/`, `xsystem4/subprojects/libsys4/`), not
included as git submodules.

## How the code is organised

| Path | Contents |
|---|---|
| `CMakeLists.txt`, `cmake/`, `build-shared-libs.sh` | native build for Android: downloads and builds SDL2, FreeType, libpng, libjpeg-turbo, libwebp, libogg, libvorbis, libffi, GNU libiconv…, then the engine, as shared libraries copied into the Android project |
| `collect-licenses.sh` | copies the licences of those libraries into the app's assets |
| `xsystem4/src/` | the engine: virtual machine, graphics, text (`text.c`), input (`input.c`), sound |
| `xsystem4/src/hll/` | the HLL libraries (`String.c`, `VSFile.c`, `TextSurfaceManager.c`…) |
| `xsystem4/subprojects/libsys4/` | file formats: `.ain`, `.afa`, images, fonts, Shift-JIS |
| `xsystem4/notes/` | upstream's notes; upstream's research records (`xsystem4/docs/checkpoints/`) were removed from this tree ([decisions](decisions.md#upstream-research-records-removed-from-the-tree)) |
| `project/` | the Android app: Gradle project, Kotlin launcher (`io.github.kichikuou.xsystem4`), SDL's Java glue |
| `tools/port/` | this fork's tools ([README](../../tools/port/README.md)) |

## What was learned

- **Read the original executable when a script stalls.** The story that
  never advanced came from a difference in how a number is read. The game's scripts were correct; what differed was a native
  function. Disassembling the `.ain` showed which function set the story
  flag; reading the English executable showed what that function does.
- **Shift-JIS and GBK are two paths.** The engine work was done on the
  Chinese edition (GBK); the English edition is Shift-JIS, and a GBK-only
  rule (full-width digits) was missing for it.
- **Bitmap fonts have their own metrics.** The `.fnl` fonts are drawn in
  whole-pixel cells that include the font's boldness; measuring and drawing
  must agree, or interface texts overlap.
- **The text can be checked without playing.** The `.ain` holds all the
  messages and the calls that break them into lines and boxes; with the
  font's widths, every line of the game can be measured offline
  ([`check_text.py`](../../tools/port/README.md#the-tools)).
- **Sound can be checked without listening.** SDL's "disk" audio driver
  writes what the engine plays to a file, which can be compared with the
  game's voice files.
