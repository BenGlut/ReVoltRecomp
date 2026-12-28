#!/bin/bash
# speed_job.sh [scale]...: route_speed.py once for each console processor speed named (default 1 2 3 1 2), in one job of the queue.
# Each run's figures and results picture go into logs/speed/<n>-x<scale>/; the figures of all are printed at the end.
cd "$(dirname "$0")/../.." || exit 1
rm -rf logs/speed; mkdir -p logs/speed; fail=0; n=0
[ -x build-measure/Re_Volt ] || { tools/run/generate.sh && tools/run/build.sh measure; } || exit 1
for s in ${@:-1 2 3 1 2}; do
  n=$((n + 1)); d="logs/speed/$n-x$s"; mkdir -p "$d"
  PSX_GUEST_CYCLE_SCALE=$s PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/route_speed.py "x$s" > "$d/log" 2>&1 || fail=1
  cp -R logs/shots "$d/"; cp logs/game.log "$d/"; grep -E "x$s:|FAIL|SPEED|miss|guest_cycle" "$d/log" | cut -c1-300
done
exit $fail
