# Re-Volt (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 3 tracks, 2 of them CD audio.
- Track 1: 49,048,608 bytes, MD5 75e292f0c9d814415a8c87758df662fa, SHA-1 db087cca280830e1dea30ad705a274da8811e418, CRC-32 42bd7f26.
- Serial SLES-01973, volume RE_VOLT. Program SLES_019.73: load 0x80010000, entry 0x800A7FD0, size 0xAB000.

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x800BB000, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4471. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh revolt-gen tools/run/generate.sh
tools/heavy_lock.sh revolt-build tools/run/build.sh
tools/heavy_lock.sh revolt-first tools/run/run.sh build-release tools/run/first_run.py
```
