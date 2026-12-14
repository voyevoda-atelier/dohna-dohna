# Dohna Dohna ~ Let's Do Bad Things Together

*Dohna Dohna* (*doHna:doHna -Issho ni Warui Koto o Shiyou-*) is a game by
AliceSoft, released in Japan in 2020, and published in English by Shiravune
in 2021 ([VNDB v27519](https://vndb.org/v27519)). It mixes a visual novel
with a management game (a hideout, recruits, a city map) and turn-based
battles in 3D dungeons. It is for adults (18+). It runs on AliceSoft's
System 4 engine (see [the engine](../engine.md)).

## Edition this port targets

The **English edition by Shiravune, download version**, for Windows: the
folder installed by its installer, with `dohnadohna_eng.exe`. This is the
only edition that was tried. Upstream's engine work was mostly done on the
Chinese edition and compared with the English one; no other edition or
version (Japanese, Chinese, other English releases) was tried with this
fork.

## Files you provide

The whole game folder as installed on Windows: the folder that contains
`AliceStart.ini`. The folder tested held 148 files, about 3.25 GB, among
them:

| File or folder | What it is |
|---|---|
| `AliceStart.ini` | start-up settings; the launcher looks for this file |
| `dohnadohna.ain` | the game's compiled scripts (AIN v14 bytecode) |
| `dohnadohnaCG.afa`, `dohnadohnaPact.afa`, `dohnadohnaSound.afa`, `dohnadohnaVoice.afa` | archives: images, parts, sound, voices |
| `dohnadohnaFont.fnl` | the game's fonts |
| `dohnadohnaEx.ex` | game data |
| `Data/` | shaders and other data |
| `Movie/` | movies |
| `SaveData/` | settings and saves (created by the game) |

The Windows executables and DLLs were copied along with the rest; which
files are strictly needed was not established, so copy the whole folder.
Copy it to `/sdcard/DohnaDohna/` on your phone (see
[getting started](../getting-started.md)).

This project provides none of these files, does not say where to get them,
and does not modify them.

## Saves

- Saves and settings are written **in the game folder**:
  `/sdcard/DohnaDohna/SaveData/` (`SaveData*.asd`, `Thumb*.qnt`, `AF*.asd`…).
  They are outside the app's private data, so they survive uninstalling or
  reinstalling the app. Back up this folder to keep them.
- The engine reads the files a Windows installation leaves in `SaveData/`:
  the settings and the record of text already read (`MsgSkip.msk`; text read
  on Windows can be skipped). The Windows `SaveData/` copied for the tests
  held no saved game, so loading a game saved on Windows was **not** tried.
- A game saved with a build that lacks the
  [`String.ToInt` fix](../engine-changes.md#full-width-digits-in-stringtoint)
  keeps its story flag at 0 and replays the first event every day: start a
  new game.

## Verified

On an Android 17 arm64 emulator set up like the inner screen of a foldable
phone (2448×1848, 420 dpi), on 28 and 29 November 2026:

- title screen, new game, prologue, auto mode, fast skip (touch and hold),
  backlog, system menu, configuration (seven tabs), achievements,
  collections (images, scenes, portraits, music with play and stop), the
  HTML manual, Alice's Mansion, save and load, back to title, quit (the
  process ends in about a second);
- the hideout (talents, garage, items, talk), the "Hustling" phase with its
  tutorials, the days following one another up to **day 4**, the city map,
  the 3D dungeon with its items and events, battles (attacks and
  animations), the capture battle, the shop (purchase debited);
- the app going to the background and back, and a change of screen size (a
  simulated outer screen);
- **voices**: the sound recorded by the test build was compared with the
  game's voice files (over 22,000): the 46 voices of the recorded passage were
  found, in the order of the script, with no clicks and no invalid samples;
- **English text**, checked offline with
  [`tools/port/text-check/`](../../../tools/port/README.md) on all 59,670
  messages: every character has a glyph in the font, no text box has more
  than three lines, four lines (sound effects) touch the window frame by a
  few pixels;
- **resources** over 75 minutes of continuous play: memory (PSS) from about
  290 MB to about 470 MB, stable around 460–470 MB in the last half hour;
  about 15% of one CPU core.

## Known issues and what was not verified

- The picture stays 16:9 (the game is 1280×720), with black bars on a
  4:3 screen such as the inner screen of a foldable phone.
- Lists scroll with **two fingers**: a one-finger drag is kept for sliders
  and drag and drop.
- In the first test, long lines were cut on the right in the backlog
  instead of wrapping; later tests list the backlog as working, and the
  notes do not say which change fixed it.
- The ▼ character in the text is drawn as a triangle; the game's font has no
  heart glyph.
- The "Okay!" button of a tutorial stays greyed out until all its pages have
  been seen: this is the game's own behaviour.
- One battle seemed stuck during the tests: the active recruit was out of
  range; moving it with the arrows unblocks the turn.
- **Not verified**: the opening movie played to the end (it loads with its
  sound, Vorbis 44.1 kHz, but stopped after about a second, probably because
  of a tap sent by the test script); the "Matching" phase; anything after
  day 4; sound, load and temperature on a real device (the app and the game
  were installed on a foldable phone, where the author has played since,
  but nothing was recorded from those sessions); Android versions other
  than 17.
