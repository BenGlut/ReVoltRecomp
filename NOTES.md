# Re-Volt: notes

Two discs, one kit, one program per disc. "Read" means read in the code or on the disc; "seen" means seen in the running game.

## Discs

| | Europe (SLES-01973) | USA (SLUS-00851) |
|---|---|---|
| Data track | 49,048,608 bytes | 37,069,872 bytes |
| MD5 | 75e292f0c9d814415a8c87758df662fa | 0159e1eaf3a5f1104ea530c4b6acbe79 |
| SHA-1 | db087cca280830e1dea30ad705a274da8811e418 | ead7f21dffc2be238da4500cd46d123b4d731f4e |
| Audio tracks | 512,449,056 and 32,163,600 bytes | same sizes |
| Video standard | PAL, 50 Hz | NTSC, 60 Hz |
| Save names | BESLES-01973RV… | BASLUS-00851RV… (no save goes from one disc to the other) |

- No LibCrypt sign in the plain code.

## Programs (read)

The disc holds eleven PS-X programs, all loaded at 0x80010000, one at a time (each replaces the one before):

| File | What | Size in memory | Entry (Europe) |
|---|---|---|---|
| SLES_019.73 | boot program: the language menu | 0xAB000 | 0x800A7FD0 |
| GAMEE/F/G/I/S.EXE | the game, one program per language | 0x110000 (E), 0x110800 | 0x800915C8 (E), 0x800915F8 (F, I, S), 0x800916D8 (G) |
| TEDITE/F/G/I/S.EXE | the track editor, one per language | 0x13D800 | 0x80034A08 |

- The boot program holds the five `cdrom:GAMEx.EXE;1` names; a game holds `cdrom:TEDITx.EXE;1` and the editor `cdrom:GAMEx.EXE;1`.
- The `CD/` directory of the disc holds byte-identical copies of all of them.
- The five games share 98.5 to 98.8 % of their code (8-instruction windows with jump targets and immediates masked); the editor shares 54 % with the
  game, the boot program 15 %. The bytes are at different places, so each language is its own code to translate, and each fixed address its own (C44).
- No other code on the disc: `tools/study/scan_code.py` finds code in the programs only (881 data files read). The ten game and editor programs are the
  "overlays" of this game: they are listed in `aot/overlays.json`, and `[runtime] overlay_region_floor = "0x10000"` lets them be translated ahead over
  the boot program's addresses. One native program per disc holds them all, and the player picks the language in the game's own menu.

## USA against Europe (read)

- Boot program SLUS_008.51 (entry 0x800A7DD8). `CD/` has the five GAMEx and TEDITx, the root only GAMEE and TEDITE; the boot program still names all five.
- TEDITE.EXE is smaller (0x11F000 in memory against 0x13D800). Entries: GAMEE 0x80091688, TEDITE 0x800348D0.
- Of 872 files on both discs, 857 are identical; the differences are the programs and SYSTEM.CNF. Cars, levels, sounds and models are the same.
- The American game program shares 99.1 % of its code windows with the European English one.

## One pressing accepted

`known_boot_sha256` (another pressing with the same boot program) is left out: the ahead-of-time list names our disc only, and on
63ee6e9c another pressing would be set up without that code (`listed_boot_program` came later). Put it back with an engine that has
it (rule C77); its value: 278b273263b71a36f9ea10940a9f75fe2d2d27e870efa30c56e45103f39ea623.

## Engine pin

The common engine kit-common-next-4 (c0a9650d) plus one commit, e30c129c on BenGlut/psxrecomp `revolt-next4`. From 91f51ea3 (function
ownership settles on every image) on, `generate` stopped in the audit of the static overlays: in the track editor programs
(TEDITE/F/G/I/S.EXE) a table at 0x80045144 and 0x80045230 is read as code, its first words decode as a jump with another one in its delay
slot, and the audit found no proof for the entry. The commit leaves such variants out of the static dispatcher, as the DLL path already
refuses them at load time. The repair of the HD textures across a GPU reset (GP1 00h, which this game does before each menu and race) is in
the common head since e5c4b86c.

## Language menu

The boot program's flag row starts on the English flag and does not wrap. From English: RIGHT once = Italian, twice = Spanish (more presses stay
there); LEFT once = German, twice = French. `FLAGS` in `tools/run/revolt.py` holds the presses; `RV_LANG=F|G|I|S` picks one in a route.

## Seen (European disc, English, 2026-12-28, Mac mini M6, hidden window, OpenBIOS)

- Power on: legal screen, Acclaim logos, the boot program's language menu, then the game; "No Re-Volt Save Data Present" on a new card.
- Single race, Toys in the Hood 1, 4 cars, 3 laps, to the results screen (`tools/run/route_race.py`): 49.73 to 49.75 VBlanks a second (PAL), no sound
  underrun, 26 instructions run by the interpreter in the whole run, no unknown dispatch. CD music and effects both heard in the engine's counters
  (`audio_stats`: cd_in and spu_out). The player's car was driven by the game's own driver (written in memory), nobody steered.
- Save: Number of Cars 4 to 3, Load / Save, Save Settings; new start of the game: 3 is shown (the game loads its settings at start); set to 2 by hand,
  Load Settings: 3 again (`tools/run/save_job.sh`). Card entry `BESLES-01973RV-Sx`.
- Menus of the English program: `tools/run/revolt.py` (C44: each language has its own addresses).

## Proofs of 0.1.0 (from the macOS kit of 74d87f3d, Mac mini M6, 2026-12-28)

`tools/run/gate_job.sh <kit.zip> [step]...` plays the kit as a new player and `tools/run/route_film.py` takes the film (`work/film`).

- Set-up by the launcher's buttons: the game opens by itself after 246 s.
- 20 minutes of single races, each restarted from the pause menu (Start, Restart Race, then Yes: "Really Restart?" stands on No): 4 races,
  49.65 to 49.86 VBlanks a second, no sound gap, music counted (`cd_in`), no unknown dispatch, 259 MB at most. The computer's sound
  device was open with the volume at 0.
- Save: written, then loaded after a restart. French, German, Italian, Spanish: menus and the start of a race.
- At 4x (measure build): one race at 49.68 to 49.75 VBlanks a second, no sound gap, about 870 MB.
- Sound of the film: -22 dBFS RMS with the game's Music Volume at its 50; music track 2 of the disc: -13.6 dBFS.

## A faster console processor: 50 pictures, but a faster race (2026-12-29)

`tools/run/speed_job.sh` (`PSX_GUEST_CYCLE_SCALE`, four runs, the first 30 s of a race stepped VBlank by VBlank):

| Console processor | New pictures a second | Ground covered by the three cars in 30 s |
|---|---|---|
| 1 (the console) | 31.3 and 31.2 | 2547-2700 |
| 2 | 50.0 (one a VBlank, 1500 of 1500) | 3294-3867 |

At 2 the race clock runs about 1.5 times faster than real time (5:41.88 on the screen for about 228 s of VBlanks); at 1 they agree. So the
game advances its race by a step that does not follow faster pictures: the setting changes the race and **stays off**. Not studied: whether
the step has a lower limit of about 1/33 s that a mod could bring to 1/50.

## Dithering

Off from 0.3.0 (kept on in 0.2.0). Compared with HD textures at 4x (car screen, Toys in the Hood 1, Ghost Town 1): "on" lays a large dot
pattern over every gradient and texture, "fine" a small one, "off" shows none and no colour bands were seen. The launcher's settings change it.

## HD textures

`tools/assets/revolt_hdpack.py` (on the shared `dualpass.py`), run by the mod `revolt.hd-textures`; engine pin above.

**Pass 2 washes a fine grain out; give it back after it** (`Art.grain`, `dualpass.regrain`; on for the 16-colour pages of the tracks).
`tools/run/grain.py`, road of the first track, grain between texels: disc 3.34, pass 1 3.34, pass 2 1.92, back to the palette 1.93; with the
grain given back 3.93, then 3.58 after the palette. Pass 1 and the palette step are not at fault. The grain of a texel is what it differs by
from the texels around that are like it (light within 24 levels), so an edge or a stain stays as pass 2 drew it. A coarse ground (grass,
stones: 23.8 on the disc) keeps its picture: 20.7 before, 23.6 after. The same holds for any game on `dualpass.py` with flat grounds.

Read in the game:

- A 16-colour page is four tiles wide (64 texels on 256) and each tile is drawn with the palette of its number: 0 to 3 along the top, 4 to 7
  below, and so on. Nothing beside the picture says so; guessing the palette from the pixels broke the letters in pass 2.
- A `0x8000` (black) in the first entry of a page palette on the disc is `0x0000` in video memory: see-through. Left as black, the second pass
  draws black specks around the letters.
- The menus' font is on `INGAME1`: cells of 12 x 8 from x 64, y 64 to 119, with no line between them. Upscaled with the whole page, the
  letters took bits of the ones above and below; each cell is now a drawing of its own with see-through all around. A game on `dualpass.py`
  with a packed font wants the same.
- The game composes one interface page itself: `INGAME2` with 64 rows of the level's `EXTRA` at row 128, those tiles keeping the level's palettes.
- Wide screens (legal, title, `AKLM*`) are sent as two halves of 128 x 256; the second pass sees them whole.
- The language menu is a page of 256 x 256, 256 colours, inside `LOADER.EXE` at `0x6ca0`, palette at `0x16ca0`, sent as it is. After it: the legal
  halves at `0x16ea0` and `0x228a0` (256 x 184, palette at +256*184), three logos at `0x2e2a0`, `0x4e4a0` and `0x6e6a0` (512 x 256, 256
  colours, sent as two halves) and the "Loading" strip at `0x8e8a0` (128 x 160, palette at `0x938a0`). The US program holds the same bytes
  `0x1f8` lower.
- The car cards are `CD/LEVELS/FRON/CARBOX.BIN`, a sheet 256 wide of 64 x 52 cards, four a row. When the car screen first shows, its top
  256 rows are sent in one block; going through the cars sends one card at a time.
- The track editor: `CD/TEDIT/TEXTURES.TPG` is seven pages of 256 x 256, 16 colours, then one of 256 colours; `PALETTES.CLT` is eight rows
  of 256. Page n is drawn with the palettes of row n, one over the whole width (not one a tile, as in the tracks), the last picture with row
  7: read in the game's draws (`gpu_frame_dump`, `route_editor.py`) after a palette taken by quarter gave a black logo and grey letters.
  Same two files on both discs. In the menu the entry asks "Track Editor ?" with No chosen: left, then cross.
- In the editor, Start opens its menu (units, pickups, adjust, save, new, load, quit); "save" asks for a start grid and then for a loop, so
  saving a track and racing on it are not tested (a script would have to build a circuit).
- Not read: `CD/LEVELS/FRON/TEXTURE.BIN` (256 x 512, 256 colours; not seen in video memory).
- Track table in `GAMEE.EXE` at `0x8009dd10`, 13 records of `0x30`, lock state at `+0x24`. The track chosen in the menus is at `0x801046a0`,
  copied to `0x80111dfc` when the race starts: the test route writes the first to open a locked track.

## Traps of the routes

- The car of the computer moves once while the track loads: a green light is three moves in a row over the ground.
- The player's car handed to the game's driver ignores the pad: hand it back before pressing Start after a race.
- Options, View Credits, does not come back with Triangle.

## To be seen

- Players and multitap: the game's texts speak of split screen and "Multiplayer" (greyed with one pad); `game.toml` sets a multitap on port 1 as a guess.
- New pictures a second, counted in the film of the race (30 s at 4x): 30 to 37 of the 50, at an uneven step: the game draws as fast as it can.
- Races to the end in the other four languages, saving a track in the editor and racing on it, championship, time trial, stunt arena; the American disc.

## Commands

Every compile and every run goes through the queue (`shared/pool.py` of the notes folder), never on this Mac by hand. Debug port 4471. The disc is
read from `ISO/`, which git ignores.

```bash
tools/run/generate.sh && tools/run/build.sh                      # a build job (pool.py kind build)
tools/run/run.sh build-release tools/run/route_race.py          # a whole race
tools/run/save_job.sh                                            # save, restart, load
```
