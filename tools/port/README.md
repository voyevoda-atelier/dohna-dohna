# Port tools

Small tools written while porting Dohna Dohna to Android: to read the game's
files, find the causes of the bugs, and check how the English text is drawn.
They contain **no game files, no dialogue and no game images** (only a few
identifiers are quoted: names of script functions in `check_text.py`, two
archive entry names in `make-icon.sh`), and they work **read-only** on
**your own copy** of the game, given as an argument.
Keep what they extract out of any repository: it is the game's content (this
folder's `.gitignore` ignores `bin/`, `out/`, `shots/`, `work/` and the
game's file formats).

None of these tools holds a key or decrypts anything: the game's archives
are read without any key, and the only decoding they do is the generic one
of the System 4 formats (compression, the fixed obfuscation of `.ain`
messages), the same as in libsys4.

```
tools/port/
├── build-apk.sh     builds the Android app (two debug APKs)
├── build-tools.sh   builds the C tools below against the libsys4 sources of this repository
├── afa/             .afa archives
├── cg/              AliceSoft images
├── ain/             .ain bytecode: disassembler, cross-references, text extraction
├── text-check/      offline check of the English text as the engine draws it
└── android/         Android only: emulator scripts, launcher icon
```

Requirements: a C compiler and zlib for the C tools (plus libpng,
libjpeg-turbo and libwebp for `cg2png`); Python 3 with the standard library
only; for `android/`, `zsh`, `adb`, `ffmpeg` (icon), `iconv` (icon) and
`sips` (macOS, screenshots). Only macOS was used; Linux should work for
everything except `sips`, but was not tried.

## Building

### The C tools

They are compiled directly against the libsys4 sources included in this
repository (`xsystem4/subprojects/libsys4`), which they do not change:

```sh
# macOS (Homebrew): zlib comes with the system
brew install libpng jpeg-turbo webp
# Debian/Ubuntu (not tried): sudo apt install build-essential zlib1g-dev libpng-dev libturbojpeg0-dev libwebp-dev
tools/port/build-tools.sh        # binaries in tools/port/bin/
```

The script finds the Homebrew prefixes with `brew --prefix`; otherwise it
uses `CFLAGS` and `LDFLAGS` as they are.

### The Android app

See [`docs/port/android.md`](../../docs/port/android.md#building).
`build-apk.sh` runs `build-shared-libs.sh` the first time (then an
incremental `ninja`) and Gradle, and writes two debug APKs to
`tools/port/out/`: `dohna-normal.apk`, and `dohna-test.apk`, which writes the
sound to `/sdcard/DohnaDohna/_test_audio.raw` instead of playing it, so that
it can be compared offline with the game's files. The manifest changed for
the test APK is always restored. Its defaults are Homebrew's paths on macOS;
`JAVA_HOME`, `ANDROID_HOME`, `ANDROID_NDK_HOME`, `HOMEBREW_PREFIX` and `OUT`
override them.

## The tools

| Tool | Purpose |
|---|---|
| `afa/afa_extract.c` | `afa_extract <archive.afa> <folder> [pattern…]`: writes the list of entries (`_list.tsv`) and extracts those whose name contains a pattern. Names are Shift-JIS: convert a pattern first, for example `"$(printf '…' \| iconv -f UTF-8 -t SHIFT_JIS)"`. Reads the data from the index table (libsys4's own extraction crashed on some v3 archives). |
| `cg/cg2png.c` | `cg2png <image> <output.png>`: converts an AliceSoft image (qnt, pcf, ajp, dcf…) to PNG with libsys4's decoder. |
| `ain/ain_dis.c` | `ain_dis <file.ain> f\|l\|s\|c\|g\|m\|a …`: disassembles a function (names and text in UTF-8), lists functions by name, finds who pushes a string, who calls a function, who reads or writes a global, who uses a message, which function contains an address. This is how `PartsHelper::GetIntFromString` and the story flag that never advanced were found ([engine changes](../../docs/port/engine-changes.md#full-width-digits-in-stringtoint)). |
| `ain/ain_xref.c` | `ain_xref <file.ain> <message number>`: the function that contains a message, and the calls or jumps to that function. |
| `ain/ain_flow.c` | `ain_flow <file.ain> > flow.txt`: walks the code once and writes, in order, the function starts, `MSG`, `CALLFUNC` and `S_PUSH`, enough to rebuild the text boxes. |
| `ain/ain_text.py` | `ain_text.py <file.ain> <folder>`: extracts the messages (`MSG1.txt`) and strings (`STR0.txt`) of a compressed `.ain`, one entry per line (`index<TAB>repr`). |
| `text-check/check_text.py` | `check_text.py flow.txt MSG1.txt STR0.txt font.fnl output/ [calibration.tsv]`: offline check of the English text as the engine will draw it (lines too long, boxes of more than three lines, missing characters, typography). Its width model follows the font cells fixed in the engine; its constants were fitted on screenshots of the prologue. |
| `text-check/fnl_widths.py` | Module: glyph widths of an `.fnl` font, Shift-JIS index, size choice as in xsystem4's `fnl_font_get_size`. |
| `text-check/fnl_coverage.py` | `fnl_coverage.py <font.fnl> <MSG1.txt>`: checks that every character of the messages has a glyph in every size of every font. |
| `text-check/ppm_measure.py` | `ppm_measure.py <shot.ppm> x0 x1 y0 y1 [threshold]`: bands of white text in a screenshot (position and width), to compare the Android rendering with the original. |
| `android/common.sh` | Settings shared by the scripts below: `ADB_SERIAL`, `SHOTS`, `SCREEN_WIDTH`, `SCREEN_HEIGHT` (default 2448×1848, an emulator set up like the inner screen of a foldable phone), `TOUCH_DEV`. |
| `android/shot.sh`, `android/t.sh` | Tap then screenshot, in screen pixels or in the coordinates of an image 700 px wide. |
| `android/two-finger-swipe.sh` | Two-finger vertical swipe sent with `sendevent`, to scroll the game's lists on an emulator. |
| `android/monitor.sh` | Memory and CPU of the game process, written to a CSV file every few seconds. |
| `android/dungeon.sh`, `android/to-opening-movie.sh` | Scripted runs of one test playthrough (dungeon steps and battles; from a day-2 save to the opening movie). Their tap positions only fit that playthrough and a 2448×1848 screen. |
| `android/make-icon.sh` | `make-icon.sh <game folder> [work folder]`: builds the launcher icon used during testing (a character's face from the title screen, on a yellow background) from **your** copy of the game and puts it in `project/app/src/main/res`. The repository keeps upstream's icon (see [decisions](../../docs/port/decisions.md#testing-icon-not-included)). Undo with `git checkout -- project/app/src/main/res`. |

## Example: checking the text

```sh
B=tools/port/bin; GAME=/path/to/DohnaDohna; T=$(mktemp -d)
python3 tools/port/ain/ain_text.py "$GAME/dohnadohna.ain" "$T"
$B/ain_flow "$GAME/dohnadohna.ain" > "$T/flow.txt"
python3 tools/port/text-check/check_text.py "$T/flow.txt" "$T/MSG1.txt" "$T/STR0.txt" \
  "$GAME/dohnadohnaFont.fnl" "$T/report"
```

The files produced contain the game's text: do not publish them.

## What was checked

On macOS (Apple silicon), on the English download edition: the five C tools
build with `build-tools.sh`; `ain_text.py`, `ain_flow` and `check_text.py`
give the same entries and the same figures as the versions used during the
port (whose messages were in French); `make-icon.sh` rebuilds, byte for byte,
the icon files of the build used during testing. The emulator scripts
were used during the port, before their comments and variable names were
translated, and have not been run since.

## Licence

These tools are under the GNU General Public License, version 2 or later,
like xsystem4 and libsys4, which they are compiled against; each source file
says so in an `SPDX-License-Identifier` line.
