# Neo Geo Launcher – Manual

For installation and system requirements, see the [README](../README.md#installation).

- [Controls in the menus](#controls-in-the-menus)
- [The library](#the-library)
- [Main menu and settings](#main-menu-and-settings)
- [Game options and game settings](#game-options-and-game-settings)
- [Run-ahead and rewind](#run-ahead-and-rewind)
- [Playing online](#playing-online)
- [Playing](#playing)
- [The in-game menu](#the-in-game-menu)
- [Your own shader presets](#your-own-shader-presets)
- [Home mode (AES) and arcade mode (MVS)](#home-mode-aes-and-arcade-mode-mvs)
- [Command line](#command-line)
- [Steam and other frontends](#steam-and-other-frontends)
- [Files and folders](#files-and-folders)

## Controls in the menus

The same controls work in the library and in-game menus. The bottom line shows the available shortcuts.

| Action | Gamepad | Keyboard |
|---|---|---|
| Move or change a value | D-pad or left stick | Arrow keys |
| Confirm | A | Enter or Space |
| Back | B | Esc or Backspace |
| Open game options (library) | Y or Right | F2 or Right |
| Cycle list filters (library) | Select / Back | Tab |
| Jump to the previous or next letter (library) | LB / RB | Page Up / Page Down |
| Go back or forward by one page (library) | LT / RT | |
| Open the main menu (library) | Start | Esc |

## The library

Select a game and press **A** to play. The title line shows the active filter and game count. Press **Select**
to cycle through all games, favourites, recently played, Neo Geo CD, AES/MVS cartridges, native, and
untranslated games. Favourites have a `*` next to the title.

To use your own game titles, put a DAT file (`.dat` or `.xml`, Logiqx XML or ClrMamePro format) in the
ROM folder. An entry whose name matches a file name without its extension sets that game's title, year
and maker.

| Status | Meaning |
|---|---|
| *Native* | The game has a compiled library. |
| *Translating* / *Queued* | Translation is running or waiting. |
| *Untranslated* | Press **A** to translate the game and play when ready. |
| *Outdated* | The translation is from an older launcher version. Press **A** to translate it again and play when ready. |
| *Failed* | The build failed. Open *Game Options → Info → Error* for details. |

The first launch translates the main and sound programs from your game files. This can take several
minutes. Press **A** on the same game again to cancel the automatic start and let translation finish.
Translations from an older launcher version are only rebuilt when you ask: press **A**, choose *Translate
now*, or use *Translate all games*. To rebuild them in the background instead, turn on
*Settings → Auto-retranslate old games*. If a game reaches code that was missed during translation, the
game stops and returns to the library.

Highlight *Error* and press **A** to copy the path to `recomp.log`, which contains the full compiler or
linker message if the build failed.

## Main menu and settings

- Use *Translate all games* to queue games without a current native library. They build one at a time. When you quit
  during a build, the launcher asks whether to cancel it or let it finish in the background.
- Use *Rescan folders* after adding or removing ROM files outside the launcher.
- Under *Updates*, choose *Check for updates*, then *Install and restart*. This works with the Linux
  AppImage, the portable Windows package and the macOS app. *Auto-check for updates* checks GitHub when the
  launcher starts and shows the new version next to the current one. Enable *Auto-install updates* to install and restart
  after any running game and translations have finished. Both options are off by default.
- The updater verifies the download's SHA-256 checksum and tries to restart with the new version in the
  AppImage or EXE filename. It keeps the old filename if the new one is unavailable or if the AppImage
  has portable `.home` or `.config` folders. If the filename changes, update any shortcuts that point to it.
- On macOS, updating needs the Command Line Tools and the app must have been moved out of the download folder, for
  example to Applications. The app keeps its name. If macOS does not allow the change, replace the app by hand.

**Settings** saves your changes as you make them.

| Entry | What it changes |
|---|---|
| Add folder | Add folders with CD images (`.chd`, `.cue` with BIN, ISO, MP3 or WAV files, `.iso`, or one of these in a `.zip`), MAME or FBNeo cartridge sets (`.zip` or `.7z`), or `.neo` files. The browser starts beside the launcher EXE or AppImage, on macOS in your home folder. On Windows, use *Drives* to switch drives. Select an existing folder to remove it from the list. |
| Default region | Japan, USA or Europe. This can affect language, text and censorship. |
| Cartridge system / Free play (arcade) | See [Home and arcade mode](#home-mode-aes-and-arcade-mode-mvs). |
| Auto-load last save state | Off by default. When on, starts each game from its newest usable save state. *Restart game* starts from the beginning. |
| Run-ahead | Off, 1 or 2 frames. See [Run-ahead and rewind](#run-ahead-and-rewind). |
| Rewind | Off by default. See [Run-ahead and rewind](#run-ahead-and-rewind). |
| Window scale | Game window size, 1× to 8×. |
| Picture width | The default [picture width](#display). |
| Start fullscreen | Applies to the library and games. |
| Fullscreen mode | Borderless (default) or Exclusive for the library and games. |
| Controls | The default [keyboard and gamepad bindings](#controls). |
| Text size | Small, Medium or Large. |
| My presets folder | Add a RetroArch slang preset folder to the in-game preset browser. |

## Game options and game settings

Open *Game Options* with **Y**. Use *Favourite* to mark the game and *Controls* to assign
[per-game bindings](#controls). The *Info* section shows the system, title
details, set name, play time and last launch.

Use *Translate now* or *Translate again* to build the game's native library, and *Retranslate* to rebuild
one. *Remove from queue* and *Cancel translation* appear when applicable.

| Under Game Settings | What it changes |
|---|---|
| Region | Use the library default or pick Japan, USA or Europe. |
| Picture width | Use *Global* to follow the library setting, or choose a width for this game. |
| CPU speed | Original, 125%, 150%, 200% or 300%. Overclocking can reduce slowdown and change game timing. |
| System | Home (AES) or Arcade (MVS) for cartridges. |
| Soft DIPs | Options such as difficulty, lives, blood or continues. The choices depend on the game. |

*Reset to defaults* restores these settings. In-game **Game Settings** also has region, CPU speed and
soft DIPs. A CPU speed change takes effect immediately. Use *Apply and restart* for region and soft DIP changes.

## Run-ahead and rewind

**Run-ahead** lets the game react to your input 1 or 2 frames earlier than on the original hardware. Many
games only show the result of a button press a few frames later. After every frame the launcher runs the next
1 or 2 frames ahead, shows the last of them and then goes back. The game itself runs exactly as without
run-ahead, picture and sound included, only the picture is earlier. This needs more CPU time: about 2 ms
per frame for 1 frame, about 3.5 ms for 2. If a game shows something a frame too early (a flicker on a
sudden change), choose fewer frames.

**Rewind** keeps the last minutes of play. Hold **R** or the right stick button (**R3**) to go back frame by
frame, then let go to play on from there. The sound is off while rewinding. Rewind uses about 20 MB of memory per
minute and keeps up to about 9 minutes. Loading a save state starts it over. Run-ahead, rewind, save states and
fast forward are off in online play.

## Playing online

Online play is experimental and has not been tested widely yet. If something goes wrong, please
[open an issue](https://github.com/vornoff/neogeo-launcher/issues) and say how you connected (address or code), how many players took part and
which message the launcher or the game window showed.

*Play Online* in *Game Options* plays a game with others over the network: against each other or together,
with rollback so that the game reacts to your own input at once. Kizuna Encounter's four-player board allows
up to four players.

1. One player chooses *Host* and *Host game*. The page shows this computer's address in the local network.
2. The others choose *Join*, type the host's address under *Host address* (or use *Paste address*) and choose
   *Join game*. Add `:port` when the host does not use port 7000.
3. When everyone has joined, the game starts on every computer. You play with your player 1 controls.

| Setting | What it does |
|---|---|
| Connect by | *Address* (home network or forwarded port) or *Code* (two players over the internet). |
| Port | UDP port of this computer, 7000 by default. |
| Input delay | Frames your input waits before it counts, 2 by default. More delay means fewer corrections on long distances. |

Everyone plays with the host's game settings (system, region, CPU speed, soft DIPs, free play). Every side
must use the same launcher version and the same game. Online games start without a memory card or arcade
backup data, and save states, restart and fast forward are off. The bottom left of the window shows your
player number, the ping and the length of the last correction. The in-game menu does not pause the game.

Over the internet two players can connect by code, without changing anything in the router: set
*Connect by* to *Code*.

1. The host chooses *Host game*. After a moment the code is copied to the clipboard; send it to the other
   player, for example in a chat.
2. The other player copies that code, chooses *Join with copied code*, and sends the answer code (also copied
   automatically) back.
3. The host copies the answer code and chooses *Paste answer code*. The game starts on both computers.

To find this computer's public address the launcher asks a STUN server (`stun.cloudflare.com`, setting
`net_stun` in `launcher.ini`); no game data goes there. If both routers block such connections, the code
does not connect: then the host forwards UDP port 7000 (or the chosen port) in the router and the others
join with *Connect by Address* and the host's public address. Three or four players use *Address*.

## Playing

### Controls

| Neo Geo input | Player 1 keyboard | Player 2 keyboard | Gamepad |
|---|---|---|---|
| Up / Down / Left / Right | Arrow keys | I / K / J / L | D-pad |
| A / B / C / D | A / S / D / F | 7 / 8 / 9 / 0 | X / A / Y / B |
| Start | Enter | 2 | Start |
| Select | Backspace | 3 | Back / Select |
| Coin (MVS) | 5 | 6 | Select |
| A+B / C+D | | | RB / LB |

Gamepads are assigned in connection order. To give a player a particular gamepad, open *Settings → Controls*,
choose the player, select *Controller*, press **A** and then any button on that gamepad. **Y** on that row
returns to connection order. A player whose gamepad is not connected uses the next free one. To change a binding, open *Settings → Controls*, choose a player,
select a keyboard or gamepad row, press **A**, then press the new key or button. You can bind A+B, C+D, B+C,
A+B+C or A+B+C+D to one key or button. The reset options restore the defaults for one player or all players.

*Menu button* on the *Controls* page chooses which gamepad buttons open the in-game menu: *Select+Start or
Home* (default), *Select+Start*, *Home* or *L3+R3*. Esc and F1 always work.

To set a layout for one game, use *Game Options → Controls* in the library or *Controls → This game* in the
in-game menu. The first edit copies the global bindings. Changes take effect immediately. *Use global controls*
removes the override.

### Keys while playing

| Input | Action |
|---|---|
| Esc, F1, or the gamepad *Menu button* | Open or close the in-game menu. Guide/Home works if it is unassigned. |
| F5 / F8 | Save / load the current state slot. |
| F6 / F7 | Choose the previous / next state slot. |
| Tab (hold) | Fast forward. |
| F11 | Toggle fullscreen for this session. |
| F12 | Save a screenshot (PNG, see [Files and folders](#files-and-folders)). The in-game menu has *Screenshot* too. |
| R or right stick button (hold) | Rewind, when *Rewind* is on and no player uses that key or button. |

## The in-game menu

*Save state* and *Load state* offer ten slots per game. Use left and right to select a slot, or press **A**
to see the slot list with save times. *Volume* adjusts audio from 0% to 100%. *Controls* opens the global
or per-game bindings, and *Game Settings* has region, CPU speed and soft DIPs.

Older save states made while playing in interpreter mode require the earlier launcher to load. Save states
of the World Heroes games made before 0.20 cannot be loaded.

*Run-ahead* and *Rewind* are the same settings as in the library. *Screenshot* saves the game picture.

*Resume* closes the menu. *Restart game* starts the game over. *Quit to library* ends the current game,
or closes the window if started directly from Steam or the command line. *Quit launcher* also closes the library.

### Display

| Entry | How to use it |
|---|---|
| Shader / Preset | Turn shaders on or off, then pick a bundled CRT preset or one from *My presets*. |
| Shader settings | *Panel & mask* adjusts the subpixel layout and mask. Open *All parameters* for the full list, or use *Reset parameters*. |
| Save for | Apply the shader choice to *All games* or *This game*. |
| Default picture width / This game width | *Auto* uses the known cartridge width, or 320 pixels for unlisted sets. CD games start at 304 pixels and switch to 320 once the game draws at the edges. *304 pixels* crops eight pixels from each side before shaders. *320 pixels* is the default. *Global* follows the default width. |
| Scaling / Fullscreen scale | Choose *Fit* to fill the available area or *Integer* for whole-number scaling. For a smaller picture in fullscreen, select *Integer* and set a cap from 1× to 20×. The cap applies with *4:3* or *Square pixels*. *Auto* uses the largest scale that fits. |
| Aspect ratio | 4:3, Square pixels or Stretch. |
| Filter | Sharp or Smooth when shaders are off. |
| Fullscreen | Saves the fullscreen setting for the library and games. |
| Fullscreen mode | Shared by the library and games. Exclusive uses the current display's desktop resolution and refresh rate. On Wayland or if exclusive mode fails, the launcher uses Borderless. F11 uses the selected mode. |
| Frame rate | *Original (VRR)* runs at 59.60 Hz, or 59.19 Hz in arcade mode. *60 Hz (vsync)* prevents tearing and runs the game slightly faster. *Auto* uses the original rate on displays of 100 Hz and above, and 60 Hz otherwise. |
| Text size | Small, Medium or Large for the library and in-game menus. |

### Your own shader presets

crt-guest-advanced, crt-royale, crt-aperture and other presets are included. *My presets folder* in the
library settings adds a folder of RetroArch slang presets (`.slangp`); in a game they appear under
*Display → Preset → My presets*. A preset needs the files it refers to (shader passes, includes, lookup
textures) at the relative paths written in it, so the simplest choice is a complete RetroArch `shaders_slang`
folder, for example a copy of [libretro/slang-shaders](https://github.com/libretro/slang-shaders). Presets you
use with RetroArch's Vulkan driver work as they are. Large presets can take a moment to load. A preset that
cannot be loaded shows *Shader error* with the reason.

## Home mode (AES) and arcade mode (MVS)

Cartridges default to **Home (AES)**. **Arcade (MVS)** has the attract loop, title countdown and credits of
the arcade board. Game options and difficulty can differ between modes. Set the default under
*Settings → Cartridge system* or change one game under *Game Options → Game Settings → System*. The change
takes effect the next time you start the game. CD discs always run in Neo Geo CD mode.

*Free play (arcade)* is on by default, so Start begins a game. Turn it off under *Settings* to use coins
and credits. Coin slot 1 gives one credit per coin and slot 2 gives two. The launcher saves the arcade
board's backup data per game. Save states load in the mode they were made in. The MVS test, bookkeeping
and coin settings menus are unavailable.

### Kizuna Encounter

The library identifies the board by the program ROM and lists the standard and *4 Way Battle Version*
entries from the same ZIP or `.neo` file. In four-player mode, players 1 and 3 share one station and
players 2 and 4 share the other. Start with player 1 or 2 and choose a team size in the game. Players 3
and 4 can also have keyboard bindings. Settings and save states are separate for each version.

### BIOS file (optional)

The launcher has built-in system functions. It reads picture and lookup-table data from a BIOS file
when one is available. BIOS code never runs.

For cartridges, the launcher checks the game's archive, then `neogeo.zip` and `aes.zip` (or `.7z`) beside the game,
then loose files in that folder or up to two levels above. Accepted files are checked by checksum.

| File | Data |
|---|---|
| `sp-s2.sp1`, `sp-s.sp1`, `sp-e.sp1` | MVS BIOS logo and lookup tables |
| `neo-epo.bin` (loose files may be named `neo-epo.sp1`) | Export AES BIOS logo and lookup tables |
| `sfix.sfix` | BIOS font, used for the US arcade warning |
| `000-lo.lo` | Sprite zoom table. The launcher uses an approximation when it is absent. |

With compatible data, games that rely on the BIOS logo show it at power-on and between arcade demos.
Start skips the home logo. In arcade mode, a coin skips the logo or regional warning.
Games with their own logo show it either way. Region, soft DIPs and free play follow the launcher settings.
UniBIOS menus and cheats are unavailable.

For CD games, put `neocd_z.rom` or `neocd.bin` beside the image or up to two folders above it. The launcher
then checks the working directory and its BIOS subfolders. Use `--bios <file>` to select a CD BIOS data
file explicitly. The launcher generates its own tables if it finds no usable file.

## Command line

Run the launcher without arguments to open the library, pass a game path to play directly, or use
`--version` to print the version. On Windows use `neogeo-launcher.exe`. On Linux you can use the AppImage
in place of `neogeo-launcher`. On macOS the program is
`/Applications/Neo Geo Launcher.app/Contents/MacOS/neogeo-launcher`.

Direct launches use your saved settings and compiled library, and count towards play time. If the library
is missing or outdated, the launcher waits for translation before opening the game. Command-line options
override settings for that run.

| Option | Meaning |
|---|---|
| `--fullscreen` | Start in fullscreen. |
| `--scale N` | Set the window scale from 1 to 8. |
| `--region jp\|us\|eu` | Pick the console region. |
| `--aes` / `--mvs` | Choose home or arcade mode for cartridges. |
| `--four-player` | Select the Kizuna Encounter four-player board. |
| `--free-play 0\|1` | Turn arcade free play off or on. |
| `--cpu-speed PERCENT` | Set CPU speed from 100% (original) to 400%. |
| `--dip N=V` | Set soft DIP option N to choice V. Both start at 0. See the `OPT` lines of `--print-dips`. |
| `--count N=V` | Set soft DIP counter N to value V. See the `COUNT` lines of `--print-dips`. |
| `--no-auto-recomp` | Require a current compiled library and skip translation. |
| `--bios <file>` | Use an explicit CD BIOS data file. |
| `--save-dir <folder>` | Choose the memory card and arcade backup folder. |
| `--print-dips` | List the game's soft DIP switches and exit. |
| `--export-neo <file>` | Export a cartridge set as a Geolith/NeoSD `.neo` file and exit. |
| `--net-host PORT PLAYERS` | Host an online game on this UDP port and wait for the other players. |
| `--net-join HOST[:PORT] PORT` | Join an online game; the second port is this computer's own. |
| `--net-delay N` | Online input delay in frames (default 2). |

### Examples

```text
./NeoGeoLauncher-0.22-x86_64.AppImage ~/roms/neogeo/mslug.zip --fullscreen
neogeo-launcher ~/roms/neogeo/kof98.zip --mvs --free-play 0
neogeo-launcher.exe "D:\ROMs\Neo Geo CD\Metal Slug.chd" --region us
```

## Steam and other frontends

Add the launcher as a non-Steam game via *Games → Add a Non-Steam Game to My Library → Browse*. Pick
`neogeo-launcher.exe` on Windows or the executable AppImage on Linux. On Steam Deck, do this in Desktop Mode
and set the file picker to *All files*.

In the shortcut's *Properties*, set the name to the game's title and put its full path in quotes under
*Launch options*. For example, `"D:\ROMs\NeoGeo\mslug.zip" --fullscreen`. Repeat for each game. On Linux and
Steam Deck, leave *Force the use of a specific Steam Play compatibility tool* off so the AppImage runs directly.

In Big Picture or Gaming Mode, **Select + Start** opens the in-game menu. If Steam Input remaps the buttons,
try the *Gamepad* layout. To compile the games before launching from Steam, use *Translate all games* in the library.
Playnite, LaunchBox, ES-DE and Lutris can also start the launcher with a game path.

## Files and folders

| What | Linux and macOS | Windows (inside the launcher folder) |
|---|---|---|
| Settings (`launcher.ini`, per-game `games/<set>.ini`) | `~/.config/neogeo-launcher` | `user\config\neogeo-launcher` |
| Save states, memory cards, arcade backup data (`mvs/`), `screenshots/` | `~/.local/share/neogeo-launcher` | `user\data\neogeo-launcher` |
| Translations and `launcher.log` | `~/.cache/neogeo-launcher` | `user\cache\neogeo-launcher` |

Deleting the cache removes translations and logs. Settings and saves live in separate folders.

For a **portable AppImage**, create folders beside it with the same filename plus `.home` and `.config`,
or run it once with `--appimage-portable-home` and once with `--appimage-portable-config`. Settings go in
`.config`. Saves and translations go under `.home`, also when your environment sets `XDG_DATA_HOME` or
`XDG_CACHE_HOME`.
