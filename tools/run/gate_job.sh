#!/bin/bash
# gate_job.sh <kit.zip> [step]...: the proofs of a release, from the kit, in one job of the queue. Steps (all when none is named): setup
# (as a new player, in remote/player), options, save (written, then loaded after a restart), lang (French, German, Italian, Spanish), soak
# (20 minutes of races with the computer's real sound device, volume 0). soaktry, when named: 6 minutes, to check the route. Each step's log and pictures go into logs/gate/<step>/.
cd "$(dirname "$0")/../.." || exit 1
Z="$1"; shift; K="$PWD/remote/player"; steps="${*:-setup options save lang soak}"; fail=0; mkdir -p logs/gate
run() { local name="$1" rc; shift; rm -rf "logs/gate/$name"; mkdir -p "logs/gate/$name"; "$@" > "logs/gate/$name/log" 2>&1; rc=$?
  cp -R logs/shots logs/player "logs/gate/$name/" 2>/dev/null; echo "== $name rc=$rc"; grep -E "FAIL|SOAK|OK|miss|under|built|VERSION|zip " "logs/gate/$name/log" | tail -8 | cut -c1-220
  [ $rc = 0 ] || { tail -5 "logs/gate/$name/log" | cut -c1-220; fail=1; }; return $rc; }
play() { tools/run/player.sh "$Z" "$K" play "$@"; }
for s in $steps; do case "$s" in
  setup)   rm -rf "$K"; run setup tools/run/player.sh "$Z" "$K" setup || exit 1 ;;
  options) run options play options ;;
  save)    rm -rf "$K/saves-player"; run save-write play save write && run save-load play save load ;;
  lang)    for l in ${LANGS:-F G I S}; do RV_LANG=$l run lang-$l play lang; done ;;
  soaktry) run soaktry play soak 6 || exit 1 ;;
  soak)    GAME_AUDIO=coreaudio run soak play soak 20 ;;
  *)       echo "unknown step $s"; fail=1 ;;
esac; done
echo "gate: fail=$fail"; exit $fail
