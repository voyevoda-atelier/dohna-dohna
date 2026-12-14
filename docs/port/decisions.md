# Decisions

The choices made during the port, with their context, the options, the
choice, the reason and the consequences: the choices recorded in the
project's notes during the port, then those made while preparing this
repository (from "Testing icon not included" on).

## Engine: scese250's xsystem4 fork

- **Context**: Dohna Dohna uses AIN v14. In November 2026 neither the
  official xsystem4 nor kichikuou's xsystem4-android app supported it.
- **Options**: scese250/xsystem4-android-dohnadohna (v1.0.0, released a week
  earlier, built for this game); AetherKiri, a Godot-based player that
  embeds xsystem4 (not examined).
- **Choice**: scese250's fork, built from source at `31a34f0`.
- **Why**: it was the only engine found that targeted this game on Android,
  and building it from source allowed fixing it.
- **Consequences**: the fork's frontend and engine are kept as they are, and
  this repository adds six small changes
  ([engine changes](engine-changes.md)).

## Fix the engine, following the original executable

- **Context**: the story stalled and the configuration did not open with the
  English edition.
- **Choice**: change the engine, not the game's files, and make it do what
  the original executable does (read in `dohnadohna_eng.exe`), rather than
  work around the symptom.
- **Why**: the game's scripts were correct; the differences were in native
  functions. The player's files stay unmodified.
- **Consequences**: no patch file to install next to the game; the fixes
  can also help other AIN v14 games, which were not tried.

## A separate application id

- **Choice**: `org.github.xsystem4.dohna`.
- **Why**: so that this build installs next to an upstream build instead of
  replacing it.

## The game on shared storage, saves in the game folder

- **Context**: upstream's launcher finds the game in a few folders of the
  shared storage, with the all-files permission.
- **Choice**: keep that; put the game in `/sdcard/DohnaDohna/`.
- **Consequences**: saves are written in `/sdcard/DohnaDohna/SaveData/`, like
  the Windows game does in its own folder: they survive reinstalling the app,
  and Windows settings can be copied across. The player grants the all-files
  permission once.

## The Back key is a right click

- **Context**: on a phone the Back key is the natural "back" gesture; the
  game's "back" is the right click.
- **Options**: keep upstream's Escape mapping; right click.
- **Choice**: right click. The configuration, which Escape used to open,
  stays reachable from the game's menu button.

## Lists scroll with two fingers

- **Context**: lists in the game scroll with two fingers in upstream's touch
  scheme.
- **Choice**: keep it.
- **Why**: a one-finger drag is needed for the game's sliders and drag and
  drop.

## Test on an emulator set up like the author's phone

- **Choice**: every change was tested on an emulator set up like the inner
  screen of the author's foldable phone (2448×1848, 420 dpi, Android 17);
  the phone received the installed app and the game afterwards, and the
  author's own play there was not part of the tests.
- **Why**: long automated test runs (taps, screenshots) on the phone itself
  heat it and get in the way of its owner.
- **Consequences**: what depends on real hardware (sound output, heat,
  speed) is not verified ([Android: testing](android.md#testing)).

## Check the text and the sound offline

- **Context**: the English text has almost 60,000 messages and the game has
  over 22,000 voice files; they cannot all be checked by playing.
- **Choice**: measure every line of text offline with the engine's own font
  rules ([`check_text.py`](../../tools/port/README.md#the-tools)), and record
  the sound with a test build to compare it with the voice files.
- **Consequences**: the text check is a model; its constants were fitted on
  screenshots of the prologue.

## Testing icon not included

- **Context**: the app built for the tests used an icon chosen by the
  author among five drafts: the face of the character Kirakira, cropped from
  the game's title screen, on a yellow background. That is game artwork.
- **Choice**: this icon is not in the repository; an app built from it shows
  upstream's icon (next entry). `tools/port/android/make-icon.sh` builds the
  testing icon from the player's own copy of the game (it contains no
  image).
- **Why**: this project adds no game content of its own.

## Launcher icon kept from upstream

- **Context**: upstream's app icon (`drawable-nodpi/dohna_icon.png`, shown
  as the launcher's logo, and the `ic_launcher` images, added or changed in
  upstream commits `740dedd` and `7a50bce`) is the icon of the game's
  Windows executable: compared with the icon resources of
  `dohnadohna_eng.exe` when this repository was reviewed, `dohna_icon.png`
  is the same picture, pixel for pixel, and the `ic_launcher` images are
  resized versions of it. The launcher's background,
  `drawable-nodpi/images.jpg` (added in `740dedd`), is the game's key art
  with its logo; where upstream took it from is not established.
- **Choice**: both are kept unchanged; this fork adds no image.
- **Why**: they are what upstream ships, and replacing them means changing
  and testing the launcher again.
- **Consequences**: these two pictures are the only game artwork in this
  repository, in the tree and in upstream's history. They belong to
  AliceSoft and would be replaced if the rights holders asked (see
  [Requests and feedback](../../README.md#requests-and-feedback)).

## A GitHub fork of an unlicensed frontend

- **Context**: the Android app code that upstream builds on
  (kichikuou/xsystem4-android, taken over by scese250: `project/` apart from
  SDL's Java glue, the root `CMakeLists.txt`, `build-shared-libs.sh`,
  `collect-licenses.sh`, the resources) has no licence: neither repository
  has a licence file, and the files have no licence notice (checked on 14
  December 2026). Without a licence, its authors keep all rights. xsystem4
  and libsys4 are under the GNU GPL version 2 or later.
- **Options**: a new repository holding a copy of upstream's history (as for
  the author's other ports); a GitHub fork of scese250's repository; a
  repository with this fork's patches only.
- **Choice** (by the author, when preparing the publication): a **GitHub
  fork** of scese250/xsystem4-android-dohnadohna.
- **Why**: GitHub's terms let users fork public repositories through
  GitHub; a separate copy of unlicensed code would not even have that.
- **Consequences**: this repository grants no licence on the unlicensed
  code, because it has none to grant. This fork's changes to xsystem4 and
  libsys4 are under the GPL version 2 or later, like the files they modify;
  its tools and documentation are under the same licence. Its one-line
  change to `project/app/build.gradle` is offered under whatever terms
  upstream gives that file.

## Upstream research records removed from the tree

- **Context**: `xsystem4/docs/checkpoints/` (1,562 files, about 36 MB)
  holds upstream's working records for the AIN v14 support: notes, logs,
  test harnesses, and disassembly listings that upstream says it took from a
  dump of the game's protected executable (Chinese edition). Some of these files
  also name the AI tools upstream used.
- **Choice**: remove the folder from this fork's tree, in a commit of its
  own. Upstream's history, which keeps it, is not rewritten.
- **Why**: the build does not use it (no build file or script outside the
  folder refers to it; the app was built from a clean clone after the
  removal), and this project does not publish disassembly listings of a
  game's executable. (The app icon inherited from upstream, above, is the
  one thing in this tree that comes from that executable.)
- **Consequences**: `xsystem4/README.md` (upstream's, kept as it is) and a
  comment in `xsystem4/src/hll/serialize_struct.c` link to files that are no
  longer in the tree; they are in upstream's history and repository.

## Upstream README not reproduced

- **Context**: upstream's README describes upstream's app, points to its
  prebuilt APKs and its CI workflow, and says that no copyrighted file is
  included, which is not the case of the two pictures above.
- **Choice**: this repository's README is the fork's own; it links to
  upstream's README at commit `31a34f0` instead of reproducing it.
- **Why**: a reader should not take upstream's releases or statements for
  this fork's.

## No continuous integration

- **Context**: upstream's workflow built and uploaded an APK on every push
  and expected upstream's signing secrets.
- **Choice**: remove it; builds are made and tested by hand. The engine's own
  workflow file, `xsystem4/.github/workflows/build.yml` (inherited from
  xsystem4), is kept: GitHub only runs the workflows of the repository's
  root `.github/` folder.

## No APK and no game file

- **Choice**: this repository provides source code only: no APK and no game
  file, and none will be sent on request. The player builds the app and
  uses their own copy of the game.

## English for the code and the documentation

- **Context**: the work was done in French; the first commits had French
  messages and a few French code comments, and the tools printed French.
- **Choice**: for this repository, the commit messages, the three code
  comments, the tools and the documentation are in English; the tools were
  renamed accordingly (`tools/port/`).
- **Consequences**: the tools were run again after translation and gave the
  same results ([what was checked](../../tools/port/README.md#what-was-checked)).
