#!/bin/bash
# player.sh <kit.zip> <new folder> <setup|play> [route mode]: what a new player does with the kit, in a hidden window and silent.
#   setup  unzip the kit into an empty folder, open the program, click Check tools, then Generate & rebuild (SETUP_CLICKS="x,y x,y" to override;
#          "none" = only a picture of the window) and wait until the built game opens by itself
#   update the same over a folder set up with an older kit (rule C83): the zip is unzipped over it, then the clicks
#   play   open the program the setup built, press PLAY in its launcher, then run tools/run/route_<mode>.py. PSX_HIDDEN_WINDOW=1 hides the
#          window and leaves the launcher in place: --hidden-window would skip it, and LNG_SCRIPT is then ignored without a word (rule C57).
#          GAME_AUDIO=coreaudio: the computer's real sound device, the game's volume set to 0 (rule C46).
# The setup gets the PATH of a terminal (~/.local/bin, Homebrew) on top of a login shell's: where this machine keeps cmake and ninja.
# Heavy. The new folder goes under remote/, which git and shared/remote.sh leave alone.
source "$(dirname "$0")/env.sh"; Z="$1"; K="$2"; L="$W/logs/player"; mkdir -p "$L" logs/shots; CUE="$(ls "$W"/ISO/*.cue | head -1)"
EXE=Re_Volt
export SDL_AUDIO_DRIVER="${GAME_AUDIO:-dummy}" SDL_AUDIODRIVER="${GAME_AUDIO:-dummy}" PSX_VSYNC=0
R=""; trap '[ -n "$R" ] && kill $R 2>/dev/null' EXIT
listening() { lsof -nP -iTCP:4471 -sTCP:LISTEN >/dev/null 2>&1; }
case "$3" in
setup|update)
  Z="$(cd "$(dirname "$Z")" && pwd)/$(basename "$Z")"; [ "$3" = setup ] && [ -e "$K" ] && { echo "$K exists"; exit 2; }
  mkdir -p "$K" && unzip -oq "$Z" -d "$K" || exit 1; K="$(cd "$K" && pwd)"; echo "zip $(shasum -a 256 "$Z" | cut -c1-16)"; cd "$K" || exit 1
  echo "VERSION $(cat VERSION)"; T=$(date +%s)
  if [ -z "$SETUP_CLICKS" ]; then                # where to click depends on the window's size, which depends on the machine's screen
    LNG_TEST_HIDDEN=1 LNG_SCRIPT="wait:60;shot:$L/probe.png;quit" zsh -lc 'exec ./$0 --disc "$1"' "$EXE" "$CUE" > "$L/probe.log" 2>&1
    size="$("$PY" -c 'import struct,sys; print("%dx%d" % struct.unpack(">II", open(sys.argv[1],"rb").read()[16:24]))' "$L/probe.png")"; echo "window $size"
    case "$size" in                               # Check tools, then Generate & rebuild
      1100x880|2200x1760) SETUP_CLICKS="323,548 366,766" ;; 1016x812|2032x1624) SETUP_CLICKS="281,514 324,766" ;;   # a Retina screen: the picture is twice the window
      *) echo "FAILED: no click positions for a window of $size: add them here (see $L/probe.png)"; exit 1 ;;
    esac
  fi
  [ "$SETUP_CLICKS" = none ] && SETUP_CLICKS=""
  S="wait:120;shot:$L/setup1.png"; n=1; for c in $SETUP_CLICKS; do n=$((n+1)); S="$S;click:$c;wait:600;shot:$L/setup$n.png"; done
  if [ -n "$SETUP_CLICKS" ]; then S="$S;wait:54000"; else S="$S;quit"; fi
  env -i PSX_VSYNC=0 SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" LNG_TEST_HIDDEN=1 LNG_SCRIPT="$S" CUE="$CUE" EXE="$EXE" \
    zsh -lc 'export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"; echo "python3: $(python3 --version)"; which cmake ninja clang; exec ./$EXE --disc "$CUE"' > "$L/setup.log" 2>&1 & R=$!
  [ -z "$SETUP_CLICKS" ] && { wait $R; R=""; tail -3 "$L/setup.log" | cut -c1-200; exit 0; }
  idle=0
  for i in $(seq 480); do
    sleep 5; grep -q "game config .*build-release" "$L/setup.log" && break; kill -0 $R 2>/dev/null || break
    # writing and compiling take as long as they take; a set-up that failed leaves the launcher open with no tool working in the kit
    if pgrep -f "$K/" > /dev/null; then idle=0; else idle=$((idle+1)); fi
    [ "$i" -ge 36 ] && [ "$idle" -ge 12 ] && { echo "no tool has worked in the kit for a minute: see $L/setup*.png"; break; }
  done
  sleep 10
  grep -q "game config .*build-release" "$L/setup.log" || { echo "FAILED: the game's window did not open"; tail -8 "$L/setup.log" | cut -c1-300
    find "$K" -name '*.log' -newer "$K/VERSION" -exec sh -c 'echo "-- $1"; tail -25 "$1" | cut -c1-300; cp "$1" "$2"' _ {} "$L" \; ; pkill -f "$K/"; exit 1; }
  echo "built, and the game's window opened by itself: $(( $(date +%s) - T )) s"; head -1 "$L/setup.log"; ls -la build-release/$EXE; du -sh .
  pkill -f "$K/build-release/"; exit 0 ;;
play)
  K="$(cd "$K" && pwd)"; listening && { echo "port 4471 is in use"; exit 1; }
  M="$K/build-release/mods"
  rm -rf logs/shots; mkdir -p logs/shots
  [ "${GAME_AUDIO:-dummy}" = dummy ] || "$PY" - "$K/build-release/settings.toml" <<'P'
import os, re, sys
p = sys.argv[1]; s = open(p).read() if os.path.exists(p) else ''
if not re.search(r'(?m)^\[audio\]', s): s += '\n[audio]\n'
body = re.search(r'(?ms)^\[audio\]\n(.*?)(?=^\[|\Z)', s); kept = ''.join(l for l in body[1].splitlines(True) if not l.startswith('volume'))
open(p, 'w').write(s[:body.start(1)] + 'volume = 0\n' + kept + s[body.end(1):])
P
  ( cd "$K/build-release" && PSX_HIDDEN_WINDOW=1 PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 LNG_TEST_HIDDEN=1 LNG_SCRIPT="${PLAY_SCRIPT:-wait:60;shot:$L/launcher.png;play}" \
      exec ./$EXE --debug-port 4471 --disc "$CUE" --memcard-dir "$K/saves-player" ) > "$L/play.log" 2>&1 & R=$!
  for _ in $(seq 1200); do listening && break; kill -0 $R 2>/dev/null || break; sleep 0.5; done
  grep -q "Play requested through the normal button action" "$L/play.log" || { echo "FAILED: the game was not started by PLAY in the launcher"; grep "\[dbg\]" "$L/play.log" | tail -3; exit 1; }
  echo "PLAY pressed in the launcher"
  : > "$L/rss.txt"; ( while p=$(lsof -nP -t -iTCP:4471 -sTCP:LISTEN | head -1); [ -n "$p" ]; do ps -o rss= -p "$p" >> "$L/rss.txt"; sleep 10; done ) > /dev/null 2>&1 &
  "$PY" "tools/run/route_${4:-race}.py" $5; c=$?
  echo "memory at most $(sort -n "$L/rss.txt" | tail -1 | awk '{printf "%d", $1/1024}') MB, $(find "$M" -type f | wc -l | tr -d ' ') files under mods/"
  grep -v 'overflow dropped' "$L/play.log" | tail -5 | cut -c1-300; exit $c ;;
*) sed -n 2,6p "$0"; exit 2 ;;
esac
