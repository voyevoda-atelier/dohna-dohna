# Getting started

How to go from this repository and your own copy of Dohna Dohna to the game
running on an Android phone. Each step links to the page that explains it in
full.

There is no ready-made APK: you build the app yourself, once. The app needs
an arm64 Android device (only `arm64-v8a` is built); upstream supports
Android 5.0 and later, but only Android 17 was tried, on an emulator set up
like a foldable phone's inner screen and, for installation, on that phone
itself. The app was only ever built on macOS (Apple silicon).

## What you need

- An arm64 Android phone or tablet with about 3.5 GB free for the game.
- A computer to build the app and copy the files, with `adb` (Android
  platform tools) and a USB cable, or another way to copy a folder to the
  phone.
- Your own copy of the game, **English edition by Shiravune, download
  version**, installed on Windows (the only edition tried; see
  [the game's page](games/dohna-dohna.md#edition-this-port-targets)). This
  project provides no game file and does not say where to get one.

## 1. Build the app

Clone this repository with git (a downloaded ZIP archive lacks the git
revision that goes into the app's version name).
Follow [Android: building](android.md#building): JDK 17, the Android SDK with
NDK `28.0.13004108`, CMake, ninja, flex and bison 3, then:

```sh
./build-shared-libs.sh
cd project && ./gradlew --console=plain assembleDebug
```

The APK is `project/app/build/outputs/apk/debug/app-debug.apk`.

## 2. Install it

Enable USB debugging on the phone, connect it, then:

```sh
adb install -r project/app/build/outputs/apk/debug/app-debug.apk
```

The app is called **doHna:doHna** (`org.github.xsystem4.dohna`).

## 3. Prepare the game folder

Take the folder where the game is installed on Windows: the one that
contains `AliceStart.ini`, `dohnadohna.ain`, the `.afa` archives,
`dohnadohnaFont.fnl`, `Data/` and `Movie/` (148 files, about 3.25 GB in the
copy tested). Copy it whole; the full list is on
[the game's page](games/dohna-dohna.md#files-you-provide). Rename the copy
`DohnaDohna`.

If you already played on Windows, its `SaveData/` folder can come along:
the settings and the record of text already read are used; loading a game
saved on Windows was not tried.

## 4. Copy the folder to the phone

```sh
adb push DohnaDohna /sdcard/
```

The result must be `/sdcard/DohnaDohna/AliceStart.ini`, not
`/sdcard/DohnaDohna/DohnaDohna/AliceStart.ini`. `/sdcard/Download/DohnaDohna/`
and `/sdcard/xsystem4/DohnaDohna/` work too
([where the app looks](android.md#where-the-app-looks-for-the-game)).

## 5. First launch

1. Open the app and tap **Grant Permission**; on Android 11 and later, turn
   on "All files access" for the app in the system settings, then go back.
2. The launcher finds the game; tap **Start Game**. If it does not, tap
   **Locate Game** and pick the folder.
3. Start a new game. Fast skip is touch and hold; the Back key acts as the
   game's right click; see [touch controls](android.md#touch-controls).

## Saves and updates

- Saves are written to `/sdcard/DohnaDohna/SaveData/`. Copy that folder to
  keep them; uninstalling or updating the app does not touch it.
- To update the app, build it again and run `adb install -r`. If Android
  refuses because the signature differs (built on another computer),
  uninstall the app first; the saves stay.
- A game saved with an older build that lacked the story fix replays its
  first event every day: start a new game
  ([why](engine-changes.md#full-width-digits-in-stringtoint)).

## Optional

- The launcher icon used during testing can be built from your copy of the
  game with [`tools/port/android/make-icon.sh`](../../tools/port/README.md#the-tools)
  before building the app.

## If something goes wrong

| What you see | Likely cause |
|---|---|
| The launcher does not find the game | the folder is not directly under `/sdcard/`, `/sdcard/Download/` or `/sdcard/xsystem4/`, `AliceStart.ini` is one level too deep, or file access was not granted (grant it in the system settings, then reopen the app); otherwise use **Locate Game** |
| The first story event comes back every day | a save made with a build that lacks the story fix: start a new game |
| The configuration screen does not open | a build without the [VSFile fix](engine-changes.md#vsfile-reads-the-save-folder) |
| A list does not scroll | use two fingers: one finger drags sliders and items |
| A battle seems stuck | the active recruit is out of range: move it with the arrows |
| `adb install` refuses to update the app | the APK was signed with a different key: uninstall first (saves are kept) |

Known limits of the port (untested parts, 16:9 picture with black bars) are
listed in the [README](../../README.md#known-limitations) and on
[the game's page](games/dohna-dohna.md#known-issues-and-what-was-not-verified).
