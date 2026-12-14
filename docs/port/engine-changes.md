# Engine changes

Six commits on top of upstream `31a34f0` (scese250's v1.0.0, 2026-11-21),
made on 28 and 29 November 2026. Each chapter gives the symptom, the cause
that was found, the fix, the files it touches, the commit in this repository
and how it was checked. All of them were checked on an Android emulator set
up like the inner screen of a foldable phone (Android 17, arm64, 2448×1848,
420 dpi) with the English download edition of the game; none was checked
separately on a phone (see [Android: testing](android.md#testing)).

The changes were first written as one commit; for this repository they were
split into one commit per change, with the same code. Only three code
comments, written in French at the time, were translated into English.

Where a chapter cites an address in `dohnadohna_eng.exe`, it is the place in
the game's English Windows executable whose behaviour the fix reproduces.
The executable was only read, to know what the original engine does; no
code from it is included.

## Contents

1. [A separate application id](#a-separate-application-id)
2. [Full-width digits in String.ToInt](#full-width-digits-in-stringtoint)
3. [VSFile reads the save folder](#vsfile-reads-the-save-folder)
4. [Text cells of .fnl fonts](#text-cells-of-fnl-fonts)
5. [The Back key acts as a right click](#the-back-key-acts-as-a-right-click)
6. [number_zen2han ends its string](#number_zen2han-ends-its-string)

---

## A separate application id

Commit `6644622`.

- **Purpose**: install this app next to an upstream build instead of
  replacing it. Upstream's `build.gradle` sets no `applicationId`, so Gradle
  uses the namespace, `io.github.kichikuou.xsystem4`.
- **Fix**: set `applicationId "org.github.xsystem4.dohna"`. The Java
  namespace (`io.github.kichikuou.xsystem4`) is unchanged.
- **Files**: `project/app/build.gradle`.
- **Checked**: the app installs under `org.github.xsystem4.dohna` on the
  emulator and on the foldable phone it was set up like.

## Full-width digits in String.ToInt

Commit `eea407c`. The most serious bug: without this change the story does
not get past its first event.

- **Symptom**: the first story event was replayed at the start of every
  day, and the hunting phase never opened.
- **Cause**: the game builds the number of the next story event from an
  event name in which the digits are written in full-width Shift-JIS
  characters. `PartsHelper::GetIntFromString` (a script function) keeps only
  the digits and passes them to the HLL function `String.ToInt`, then sets
  the story flag with the result. xsystem4 implemented `ToInt` with
  `atoi()`, which stops at the first full-width digit and returns 0, so the
  story flag stayed at 0. The original executable first converts the
  full-width digits `０`–`９` (bytes `82 4F`–`82 58`) and the full-width
  period (`81 44`) to ASCII, character by character, and then reads the
  number (`dohnadohna_eng.exe` 0x6857f0, called by `ToInt` and `ToFloat`).
  The fork already did this for GBK (the Chinese edition), not for
  Shift-JIS.
- **Fix**: the same conversion before `atoi()` and `atof()` in
  `String.ToInt` and `String.ToFloat`.
- **Files**: `xsystem4/src/hll/String.c`.
- **Checked**: on the emulator, after the first "Hustling" phase the story
  moved on to the next event, then again on day 2, and the hunting phase
  opened. A save made with a build without this fix keeps the story flag at
  0: start a new game.
- **Found with**: [`tools/port/ain/ain_dis.c`](../../tools/port/ain/ain_dis.c),
  by following who reads and writes the story flag in the game's bytecode.

## VSFile reads the save folder

Commit `d03fc99`.

- **Symptom**: the configuration screen did not open.
- **Cause**: the HLL library `VSFile` opened its `.vsf` files
  (`3DConfig.vsf`) in the game folder; the original engine keeps them in the
  save folder.
- **Fix**: look in the save folder first; when reading, a file left in the
  game folder is still accepted.
- **Files**: `xsystem4/src/hll/VSFile.c`.
- **Checked**: on the emulator the configuration opens, with its seven tabs.

## Text cells of .fnl fonts

Commit `34e5039`.

- **Symptom**: small interface texts were squeezed together: captions of
  the Yes/No dialogs, recruit sheets, headers.
- **Cause**: for AIN v14 text in an `.fnl` font (the game's own bitmap font
  format), the original engine puts each character in a cell: the glyph
  width scaled to the requested size and rounded **up** to whole pixels,
  plus twice the edge width, which includes the font's boldness (the "太さ",
  thickness, given by `SetFont` and by the text decoration of the parts
  engine). xsystem4 ignored the boldness and did not round the advance
  (`dohnadohna_eng.exe` 0x69b070).
- **Fix**: use those cells when drawing and measuring v14 text in an `.fnl`
  face; `TextSurfaceManager.GetFontWidth` measures the same cells.
- **Files**: `xsystem4/src/text.c`, `xsystem4/include/gfx/font.h`,
  `xsystem4/src/hll/TextSurfaceManager.c`.
- **Checked**: visually on the emulator, on the screens listed above.
  Remaining differences: about 1 px on odd font sizes, and about 1 px in the
  vertical position.

## The Back key acts as a right click

Commit `54a69d1`.

- **Symptom**: Android's Back key was mapped to Escape, which opened the
  configuration in the middle of a dialogue and did nothing on the other
  screens.
- **Cause**: the game's "back" action is the right click: it closes screens,
  cancels Yes/No dialogs and hides the text window.
- **Fix**: map the Back key to the right mouse button.
- **Files**: `xsystem4/src/input.c`.
- **Checked**: on the emulator, Back closes the Talent screen and the other
  screens, cancels Yes/No dialogs, closes the phase choice, and hides the
  text window in a dialogue. The configuration stays reachable from the
  game's menu button.

## number_zen2han ends its string

Commit `6944447`.

- **Symptom**: a string such as "１2" (full-width 1, ASCII 2) became "122".
- **Cause**: libsys4's `number_zen2han` converts full-width digits in place;
  the result is shorter than the input, but no terminating NUL was written,
  so the old tail stayed.
- **Fix**: write the NUL.
- **Files**: `xsystem4/subprojects/libsys4/src/string.c`.
- **Checked**: by reading the code; no separate test is recorded.
