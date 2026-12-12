# Neo Geo Launcher

Play Neo Geo cartridge and CD games on Linux and Windows. The launcher recompiles each game's 68000 code
so it runs natively on your CPU, while the video and sound chips are emulated.

You bring your own cartridge sets and disc images. No game data or BIOS files are included, and everything
the launcher builds stays on your computer.

![Library](docs/screenshots/library.png)

[Download](../../releases/latest) · [Manual](docs/MANUAL.md) · [Changelog](CHANGELOG.md)

## Support

If you want to support the project, you can buy me a döner:

<p align="center">
  <a href="https://www.buymeacoffee.com/vornoff"><img src="https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20d%C3%B6ner&amp;emoji=%F0%9F%A5%99&amp;slug=vornoff&amp;button_colour=941F29&amp;font_colour=FFF3D6&amp;font_family=Cookie&amp;outline_colour=000000&amp;coffee_colour=ffffff" alt="Buy me a döner" /></a>
</p>

## Features

| System | Formats | Notes |
|---|---|---|
| **AES / MVS** | MAME/FBNeo ZIP sets and `.neo` files | [Home or arcade mode](#home-and-arcade-mode) |
| **Neo Geo CD** | CHD and CUE/BIN disc images | CD audio and memory card |

- A library you can use with a gamepad, with filters and play time per game.
- Key and button mapping for all games or for individual games.
- 10 save slots per game, optionally loading the latest one when a game starts.
- CRT shaders, a 304- or 320-pixel picture width before shaders and an integer scale limit for fullscreen.
- Borderless or exclusive fullscreen. On VRR displays games can run at their original refresh rate
  (59.60 Hz at home, 59.19 Hz in the arcade), otherwise at 60 Hz with vsync.
- Region, soft DIPs and CPU speed per game.
- Updates from inside the launcher.

### What's new in 0.18

- Fixed a black screen when starting a Neo Geo CD game.
- Starting a game with a controller on Windows keeps the focus in the game.
- Exclusive fullscreen for the library and games.
- Option to load the latest save state when a game starts.
- Less GPU use while the library is idle.

All earlier changes are in the [changelog](CHANGELOG.md).

![In-game menu](docs/screenshots/ingame-menu.png)
![Display settings](docs/screenshots/display-menu.png)

### How a game becomes native

The first time you start a game, you can already play it while the launcher translates its 68000 code to C
and compiles it in the background. From then on the compiled code is used. If a game reaches a routine
the translation doesn't cover yet, it runs in the interpreter, and the launcher can add that routine to the
compiled version after you quit.

The goal is a complete static recompilation: every game running entirely from compiled code, without an
interpreter. Each release covers more code ahead of time and relies less on the interpreter.

To prepare everything in advance, choose *Translate all games* in the main menu, or *Translate now* for a
single game. If a translation fails, the game still plays, and *Game Options → Error* shows why.

The original hardware's timing is kept, including its slowdown in busy scenes. If you'd rather play without
it, raise *CPU speed* in the game's settings.

### Home and arcade mode

Cartridges start in home mode (AES). For the arcade attract loop and credits (MVS), choose
*Settings → Cartridge system*, or set *Game Settings → System* for a single game.

Free play is on by default. To play with credits, turn it off under *Settings → Free play (arcade)* and
insert coins with *Select* on a gamepad or the *Coin* key (5 and 6 by default). High scores and other
arcade backup data are saved per game.

Games with a four-player arcade version show up twice in the library, once for each version.

### Your own shader presets

crt-guest-advanced, crt-royale, crt-aperture and other presets are included. To add your own, point
*Settings → My presets folder* at a complete RetroArch `shaders_slang` folder, so the relative paths inside
the presets keep working. In a game, open *Display → Preset → My presets*. Presets you use with RetroArch's
Vulkan driver work too. Large presets can take a moment to load.

## Installation

Download the latest version from the [releases](../../releases). On first start, add your ROM folders under
*Start → Settings → Add folder*.

### Windows

Windows 10 or 11, 64-bit, with an OpenGL 3.3 graphics driver.

1. Unpack `NeoGeoLauncher-<version>-windows-x64.zip` to a folder with a short path, for example
   `C:\Games\NeoGeoLauncher`.
2. Start `neogeo-launcher.exe`. If SmartScreen warns about an unknown publisher, choose *More info → Run
   anyway*.

Everything needed for translating games is included. Settings, saves and translations are kept in the
`user\` folder next to the EXE.

### Linux

64-bit x86 Linux with glibc 2.34 or newer and OpenGL 3.3.

1. Make the AppImage executable: `chmod +x NeoGeoLauncher-<version>-x86_64.AppImage`
2. Start it.

Translating games needs Python 3 and a C compiler from your distribution. `ccache` is optional and makes
translating a game again faster.

| Distribution | Translation tools | Only if the AppImage doesn't start |
|---|---|---|
| Debian / Ubuntu | `sudo apt install python3 gcc libc6-dev` | `sudo apt install libfuse2` (Ubuntu 24.04: `libfuse2t64`) |
| Fedora | `sudo dnf install python3 gcc` | `sudo dnf install fuse-libs` |
| Arch | `sudo pacman -S --needed python gcc` | `sudo pacman -S --needed fuse2` |

### SteamOS and Steam Deck

SteamOS ships without the C library headers, so translating fails with `stdint.h: No such file or
directory` until you install them. In Desktop Mode, open Konsole and run:

```sh
sudo steamos-readonly disable
sudo pacman -S --needed gcc glibc linux-api-headers
sudo steamos-readonly enable
```

A SteamOS update can remove these packages again. If games stop translating after an update, run the
commands once more. To start games from Gaming Mode, see [Steam and other frontends](docs/MANUAL.md#steam-and-other-frontends)
in the manual.

### BIOS files

BIOS files are optional. The launcher reads data from them, such as the cartridge BIOS logo, but never runs
BIOS code. CD games look for them next to the disc image. The [manual](docs/MANUAL.md#bios-file-optional)
lists the file names and where the launcher looks.

### Updates

Use *Main menu → Updates*. To update by hand, replace the AppImage or unpack the new Windows ZIP over the
old one. Your settings and saves stay in place. The [manual](docs/MANUAL.md#files-and-folders) lists where
the launcher stores its files.

## Known issues

- **Long paths on Windows:** translating can fail if the launcher's folder path is longer than about
  185 characters. Use a short folder such as `C:\Games\NeoGeoLauncher`.
- **Virus scanners on Windows:** a scanner may block or delete a compiled game. Check its history, then
  choose *Translate again*.
- Some arcade sticks and other controllers need an SDL gamepad mapping.
- Some games pick attract mode scenes based on timing, so their demos can play out differently than on
  the original hardware.
- **macOS:** there is no package, but the launcher can be built from source (contributed, Intel Macs).
- **Not supported:** Windows on ARM, 32-bit systems and Android.

### Reporting a problem

Please open an issue and include:

- your system (Windows or Linux) and the launcher version from the library's title line
- the game, its status and the *Error* line from its options
- `launcher.log` from the cache folder: `user\cache\neogeo-launcher` on Windows,
  `~/.cache/neogeo-launcher` on Linux
- if a translation failed, `recomp\<id>\recomp.log` from the same folder
- on Windows, the full path of the launcher folder (you can replace your user name)

## License

The launcher's own code is released under the MIT License (`LICENSE`). Neo Geo is a trademark of SNK. This
project is not affiliated with or endorsed by SNK.

Third-party components keep their own licences:

- [neogeorecomp](https://github.com/sp00nznet/neogeorecomp) (68000 to C translator, adapted): MIT
- [Musashi](https://github.com/kstenerud/Musashi) (68000 interpreter): MIT
- [chips](https://github.com/floooh/chips) (Z80): zlib
- [ymfm](https://github.com/aaronsgiles/ymfm) (YM2610): BSD-3-Clause
- [libchdr](https://github.com/rtissera/libchdr) (CHD reader): BSD-3-Clause
- [miniz](https://github.com/richgel999/miniz) (ZIP reader, shipped with libchdr): MIT
- [Dear ImGui](https://github.com/ocornut/imgui): MIT
- [librashader](https://github.com/SnowflakePowered/librashader) (loaded at run time): MPL-2.0
- [SDL](https://github.com/libsdl-org/SDL) (window, input, sound): zlib
- [Press Start 2P](https://github.com/google/fonts/tree/main/ofl/pressstart2p) (menu font): SIL OFL 1.1
- MAME (cartridge protection algorithms, load layouts, game metadata): BSD-3-Clause
- Shader presets and passes from [libretro/slang-shaders](https://github.com/libretro/slang-shaders) and
  others, each under its authors' licence, listed in `third_party/shaders/LICENSES.md`
- Windows package only: [Python](https://www.python.org) embeddable package (PSF License) and
  [TinyCC](https://repo.or.cz/tinycc.git) (LGPL-2.1). All licence texts are in the package's `licenses\`
  folder.

<br>

<p align="center">
  <a href="https://www.buymeacoffee.com/vornoff"><img src="https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20d%C3%B6ner&amp;emoji=%F0%9F%A5%99&amp;slug=vornoff&amp;button_colour=941F29&amp;font_colour=FFF3D6&amp;font_family=Cookie&amp;outline_colour=000000&amp;coffee_colour=ffffff" alt="Buy me a döner" /></a>
</p>
