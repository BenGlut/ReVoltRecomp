#!/bin/bash
# check_job.sh [race|save|hd|vram]...: the game's routes one after another on the program just built, each with its pictures in logs/<name>/.
# A queue job of kind play: one line per route, "name rc=N"; the exit code is 1 when one of them failed. hd makes the pack first (pass 1 only).
source "$(dirname "$0")/env.sh"
bad=0
for what in "${@:-race}"; do
  rm -rf "logs/$what"
  case "$what" in
    race) tools/run/run.sh build-release tools/run/route_race.py > logs/route.log 2>&1; rc=$? ;;
    save) tools/run/save_job.sh > logs/route.log 2>&1; rc=$? ;;
    vram) tools/run/run.sh build-release tools/run/study_vram.py > logs/route.log 2>&1; rc=$? ;;
    hd)   "$PY" tools/assets/revolt_hdpack.py ISO/*Europe*.cue --out work/pack > logs/route.log 2>&1 &&
          GAME_HD=work/pack IR=4x tools/run/run.sh build-release tools/run/route_hd.py >> logs/route.log 2>&1; rc=$? ;;
    *)    echo "unknown route $what"; rc=1 ;;
  esac
  mkdir -p "logs/$what"; mv logs/route.log logs/game.log "logs/$what/"; [ -d logs/shots ] && mv logs/shots "logs/$what/shots"
  echo "$what rc=$rc"; grep -E "VBlanks|underruns|hd |FAILED|unknown dispatches" "logs/$what/route.log" | tail -8
  [ $rc = 0 ] || bad=1
done
exit $bad
