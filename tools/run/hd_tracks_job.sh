#!/bin/bash
# hd_tracks_job.sh: every track opened once with the HD pack (both passes when work/hd-dual is there, else pass 1), on the measure build.
# "langs": the languages only. route_tracks.py per track, then the start and main menu in the five languages; figures and pictures go to logs/hd-tracks/.
cd "$(dirname "$0")/../.." || exit 1
rm -rf logs/hd-tracks; mkdir -p logs/hd-tracks
pack=work/hd-dual; [ -f "$pack/Hashes.ini" ] || pack=work/hd-study
[ -f "$pack/Hashes.ini" ] || python3 tools/assets/revolt_hdpack.py "$(ls ISO/*.cue | head -1)" --out "$pack" 2>&1 | tail -4
rc=0
tracks="0 1 2 3 4 5 6 7 8 9 10 11 12"; [ "$1" = langs ] && tracks=""
for n in $tracks; do
  rm -rf logs/shots
  RV_TRACK=$n GAME_HD="$pack" IR=4x tools/run/run.sh build-measure tools/run/route_tracks.py > "logs/hd-tracks/$n.log" 2>&1 || { rc=1; tail -3 "logs/hd-tracks/$n.log"; }
  cp logs/shots/track-*.png logs/hd-tracks/ 2>/dev/null
  for f in logs/shots/*failed.png; do [ -f "$f" ] && cp "$f" "logs/hd-tracks/$n-failed.png"; done
  grep -E "track $n: applied" "logs/hd-tracks/$n.log"
done
for l in E F G I S; do
  rm -rf logs/shots
  RV_LANG=$l GAME_HD="$pack" IR=4x tools/run/run.sh build-measure tools/run/route_hd_lang.py > "logs/hd-tracks/lang-$l.log" 2>&1 || { rc=1; tail -3 "logs/hd-tracks/lang-$l.log"; }
  cp logs/shots/lang-*.png logs/hd-tracks/ 2>/dev/null
  grep -E "hd $l [a-z]+: applied" "logs/hd-tracks/lang-$l.log"
done
echo "pack $pack: $(head -c 300 "$pack/status.txt" 2>/dev/null)"
exit $rc
