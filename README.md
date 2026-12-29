<h1 align="center">Re-Volt Recompiled</h1>

<p align="center">
  <b>The radio-controlled car racing game of the PlayStation, running as a native program on your computer.</b><br>
  Full speed, the music of the disc, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/re-volt/"><img src="docs/readme/site.svg" width="460" alt="Visit the game page: videos, features and install guide"></a>
</p>

<p align="center">
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/re-volt/install/macos/"><img src="docs/readme/macos.svg" height="44" alt="Install on macOS"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/re-volt/install/windows/"><img src="docs/readme/windows.svg" height="44" alt="Install on Windows"></a>
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/re-volt/install/linux/"><img src="docs/readme/linux.svg" height="44" alt="Install on Linux"></a>
  <a href="https://discord.gg/Ad9BwSzctP"><img src="docs/readme/discord.svg" height="44" alt="Join the Discord"></a>
</p>

<p align="center">
  <a href="https://github.com/BenGlut/ReVoltRecomp/releases/latest"><img src="https://img.shields.io/github/v/release/BenGlut/ReVoltRecomp?label=version&color=2bb3c0" alt="Latest version"></a>
  <a href="https://github.com/BenGlut/ReVoltRecomp/releases"><img src="https://img.shields.io/github/downloads/BenGlut/ReVoltRecomp/total?color=555" alt="Downloads"></a>
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="A radio-controlled car races along a street, past a parked red car" width="560">
</p>

<p align="center"><sub>Recorded from this port, played by a script, at four times the resolution of the console, shown at 25 pictures a second.</sub></p>

<div align="center">

| <img src="docs/readme/start.svg" width="36" height="36" alt=""> | <img src="docs/readme/speed.svg" width="36" height="36" alt=""> | <img src="docs/readme/played.svg" width="36" height="36" alt=""> | <img src="docs/readme/region.svg" width="36" height="36" alt=""> |
|:---:|:---:|:---:|:---:|
| **No BIOS to find** | **Original speed** | **Music from your disc** | **5 languages** |

</div>

<p align="center">
  The guide in your language:
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/games/re-volt/">English</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/fr/games/re-volt/">Français</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/de/games/re-volt/">Deutsch</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/es/games/re-volt/">Español</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/it/games/re-volt/">Italiano</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pt/games/re-volt/">Português</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/pl/games/re-volt/">Polski</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ru/games/re-volt/">Русский</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/zh/games/re-volt/">中文</a> ·
  <a href="https://benglut.github.io/Recomp-Playstation-Games-PSX/ja/games/re-volt/">日本語</a>
</p>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data
> from the disc. The game is built on your computer from your disc image.

**Languages in the game:** 🇬🇧 English · 🇫🇷 French · 🇩🇪 German · 🇪🇸 Spanish · 🇮🇹 Italian

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [HD textures](#hd-textures)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [framework](#framework), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

| | | |
|:---:|:---:|:---:|
| <img src="docs/screenshots/language.jpg" alt="The language menu of the disc: a flag to choose"> | <img src="docs/screenshots/main.jpg" alt="The main menu"> | <img src="docs/screenshots/car.jpg" alt="The car selection"> |
| <img src="docs/screenshots/start.jpg" alt="The start of a race in a street"> | <img src="docs/screenshots/race.jpg" alt="The car races in the street"> | <img src="docs/screenshots/results.jpg" alt="The results of the race"> |

<p align="center"><sub>Pictures from this port, at four times the resolution of the console.</sub></p>

## What works

| | | |
|---|---|---|
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Races** | Single races on the first track (Toys in the Hood 1), played to the results. The other tracks and modes are not tested yet |
| <img src="docs/readme/i-speed.svg" width="24" height="24" alt=""> | **Speed** | The full speed of the European disc (50 Hz), measured during 20 minutes of races. The game itself draws 30 to 37 new pictures a second in a race |
| <img src="docs/readme/i-start.svg" width="24" height="24" alt=""> | **Sound** | Music and effects of the disc; no gap in the 20 minutes |
| <img src="docs/readme/i-adds.svg" width="24" height="24" alt=""> | **Memory card** | Settings saved, then loaded after a restart |
| <img src="docs/readme/i-played.svg" width="24" height="24" alt=""> | **Track editor** | It starts and its screens are drawn. Saving a track and racing on it are not tested |
| <img src="docs/readme/i-region.svg" width="24" height="24" alt=""> | **Languages** | English raced to the results; French, German, Italian and Spanish through the menus to the start of a race |
| <img src="docs/readme/i-disc.svg" width="24" height="24" alt=""> | **BIOS** | None to find: the free OpenBIOS is built in |

This is a **first version**. A script played it on macOS (Apple Silicon), with the player's car driven by the game's own computer driver;
no person has played it yet, and a real controller is not tested. On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a script built the 0.1.0 kit and drove in a race on the first track (speed and sound were not measured there). On Linux: installed from the kit on a
fresh Ubuntu 24.04 (x86-64) with the packages below; the game starts. Speed, sound and a graphics card were not tested there. Tell us how far you get:
[open an issue](https://github.com/BenGlut/ReVoltRecomp/issues) with your system and the place in the game.

## HD textures

The kit holds no artwork: the game makes its pictures 4 times larger **from your own disc**, on your computer.

1. In the launcher, open **Mods** and turn on **HD Textures (from your disc)**.
2. Wait for the progress bar, once: about a minute and a half on a Mac mini M6, with the download of the AI tool the first time.
3. Press **Play**.

This is DualPass HD: a first pass rounds the outlines, then an AI (Real-ESRGAN, on your graphics card) smooths the result. Without a
suitable graphics card, or with the second pass turned off, you get the first pass alone. The renderer must be OpenGL.

It covers the pictures shown while the game starts (legal notices, logos, "Loading"), the flags of the language menu, the cars and their
cards, the tracks, the menus, the letters, the counters and the track editor's screens.

## Play in four steps

### 1. Download the game for your system

| macOS | Windows | Linux |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |
| **Played by a script** | First minutes played by a script | Starts on Ubuntu 24.04, not yet played |

All are on the **[latest release page](https://github.com/BenGlut/ReVoltRecomp/releases/latest)**. Unzip yours into a folder of its
own, for example `Documents/Re-Volt`.

### 2. Have your disc image ready

You need the **European (PAL) disc, SLES-01973**, as a `.cue` file with **all 3 `.bin` files** beside it. Tracks 2 and 3 are music:
if one is missing, the disc is refused. To make an image from your own disc, use [redumper](https://github.com/superg/redumper) with
a CD drive. The American disc (SLUS-00851) is not supported yet.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer and some libraries: the Ubuntu 24.04 command below installs them. On another system, install the same packages under the names they have there. |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Re_Volt`** (`Re_Volt.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild…** and wait: about 4 minutes on a Mac mini M6, longer on an older computer.
4. The launcher opens by itself. Click **Confirm BIOS and Disc**, then **▶ PLAY**.

The first screen of the game is a flag: **Left** and **Right** choose the language, **Start** confirms.

**Updating:** unzip the new kit over the same folder, open `Re_Volt` and click **Generate & rebuild**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once
> on the folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/Re-Volt
> ```

## Controls

The buttons of the original pad, on the keyboard, with the game's own setting (configuration A):

| Pad | Key | In a race | In the menus |
|:---:|:---:|---|---|
| D-pad | Arrow keys | Steer | Move |
| Cross | `X` | Accelerate | Choose |
| Square | `Z` | Reverse | |
| Circle | `S` | Change camera | |
| Triangle | `A` | | Go back |
| R1 | `W` | Fire weapon | |
| L1 | `Q` | Flip the car back | |
| L2 | `E` | Put the car back on the track | |
| R2 | `R` | Rear view | |
| Start | `Enter` | | |

The game's own **Options → Controller Settings** changes what a button does. Every key can be changed in the launcher's
**Controller** page.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European version, SLES-01973, is supported. Choose the `.cue` file, not a `.bin`, and keep all 3 `.bin` files in the same
folder, with their names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

Python is too old: it must be 3.11 or newer, and the one that comes with macOS is not. Install a newer one with
`brew install python`, then open the game from a new Terminal window. `python3 --version` shows which one is used.
</details>

<details>
<summary><b>The language I want is not on the right</b></summary>

The row of flags does not wrap around: from the English flag, some languages are to the left, some to the right.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/ReVoltRecomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

The kit is the simple way to play. To work on the project, with the tools of step 3:

```bash
git clone --recursive https://github.com/BenGlut/ReVoltRecomp
```

```bash
cd ReVoltRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Re_Volt
```

## Framework

The game's MIPS code is translated to C ahead of time by [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), then
compiled for your computer. The launcher is [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui).
[NOTES.md](NOTES.md) explains how the disc and its programs work.

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `aot/`, `seeds/` | Configuration of the game and list of its programs and functions |
| `tools/` | Checks, the scripts that play the game, measures |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`CHANGELOG.md`](CHANGELOG.md) | How the game works; what changed |

## Credits

- **[psxrecomp and recomp-ui](https://github.com/RetroPortingToolKit)**: the recompiler, the runtime and the launcher.
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux/tree/main/src/mips/openbios)** of the PCSX-Redux project (MIT): the free PlayStation BIOS.
- No earlier study of this PlayStation version was used: what [NOTES.md](NOTES.md) says was read in our own copy of the disc.

## License

[PolyForm Noncommercial 1.0.0](LICENSE) for this project's own work. The submodules keep their own licenses.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by the owners of Re-Volt. Names and pictures belong to their owners.
No game data is distributed here: use a disc you own, and keep the built game for yourself.

<!-- retcomm-readme-raid -->
---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
<!-- /retcomm-readme-raid -->
