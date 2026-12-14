# Dohna Dohna port: documentation

This folder explains what was done to make the English edition of
*Dohna Dohna ~ Let's Do Bad Things Together* (AliceSoft, published in
English by Shiravune) playable on an Android phone, and why. It is written
for players who want to install the game, for people who want to port
another System 4 game, and for anyone curious about how this game works.
Upstream's own documentation is not reproduced here: see
[upstream's README](https://github.com/scese250/xsystem4-android-dohnadohna/blob/31a34f0/README.md).

The project is an unofficial fan project. This repository contains no file
of the game: every page assumes you have your own copy. It does contain two
pictures of the game inherited from upstream, the app icon (the icon of the
game's executable) and the launcher's background (the game's key art)
([decisions](decisions.md#launcher-icon-kept-from-upstream)), and its code
quotes a few identifiers from the game's scripts, but no dialogue. The
game is for adults; this repository contains no adult content.

It is a GitHub fork of scese250's repository, whose Android app code has no
licence; the engine and this fork's changes to it are under the GNU GPL
version 2 or later ([decisions](decisions.md#a-github-fork-of-an-unlicensed-frontend)).

## Why

Dohna Dohna is a long game, much of it reading and menus, which suits a
phone; its PC edition runs on Windows. Its scripts run on AliceSoft's
System 4 engine, which the open-source xsystem4 reimplements, so the files
the player already owns can run unchanged on another platform. An Android
build of xsystem4 for this game existed (scese250's), but with the English
edition the story stalled after its first event; this fork fixes that and a
few other differences from the original engine.

## Scope

| Game | Edition this port targets | Status |
|---|---|---|
| Dohna Dohna ~ Let's Do Bad Things Together ([VNDB](https://vndb.org/v27519)) | English edition by Shiravune, download version, for Windows | Tested on an emulator up to day 4 of the story ("Matching" phase not reached); installed on a foldable phone, where the author has played since, without recorded checks |

**Platforms:** Android. iOS and desktop builds have not been attempted (the
upstream engine, xsystem4, also runs on desktop systems).

## Using the port

- [Getting started](getting-started.md): from this repository and your own
  copy of the game to the game running on a phone, step by step.
- [Dohna Dohna](games/dohna-dohna.md): the edition, the files to provide,
  saves, what was verified, known issues.

## Engine and platform

- [The engine](engine.md): what System 4 and xsystem4 are, where this fork
  comes from, how the code is organised, what was learned.
- [Engine changes](engine-changes.md): one chapter per change, with the
  symptom, the cause, the fix, the files, the commit and how it was checked.
- [Decisions](decisions.md): the choices made along the way, with their
  reasons and consequences.
- [Android](android.md): building the APK, where the app looks for the game,
  touch controls, testing.
- [Tools](../../tools/port/README.md): the tools written during the port.

## How the work was done

The port was done on 28 and 29 November 2026 as a personal hobby project.
Its author chose what to port, provided the game and made the decisions
recorded in [decisions](decisions.md); the checks listed in these pages
were made on an Android emulator set up like the inner screen of the
author's foldable phone, on which the app and the game were then installed
(the author has played there since; nothing was recorded from those
sessions). An AI assistant did much of
the investigation and wrote most of the engine changes, the tools and the
documentation, under the author's direction. Every page says what was verified and what was not.

Continuous integration is not maintained in this fork: upstream's GitHub
workflow was removed, and builds are made and tested by hand (the engine's
own `xsystem4/.github/workflows/` file, inherited from xsystem4, is not in
the repository's root `.github/` folder, so GitHub does not run it).
