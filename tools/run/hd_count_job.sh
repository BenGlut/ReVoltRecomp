#!/bin/bash
# hd_count_job.sh [build] [ai]: rule C29 on the measure build as the tree stands: the study pack is made again when the tool
# changed, then route_hd.py counts applied, matched and drawn screen after screen. "ai": count a second time with a pack made with both DualPass HD passes. Figures and pictures: logs/hd-count/.
cd "$(dirname "$0")/../.." || exit 1
rm -rf logs/hd-count; mkdir -p logs/hd-count
cue="$(ls ISO/*.cue | head -1)"
if [ ! -f work/hd-study/Hashes.ini ] || [ tools/assets/revolt_hdpack.py -nt work/hd-study/Hashes.ini ]; then
  rm -rf work/hd-study; python3 tools/assets/revolt_hdpack.py "$cue" --out work/hd-study 2>&1 | tail -4
fi
if [[ " $* " == *" build "* ]]; then
  tools/run/build.sh measure > logs/hd-count/build.log 2>&1 || { tail -20 logs/hd-count/build.log; exit 1; }
fi
count() {   # <pack> <folder for the figures>
  mkdir -p "$2"; GAME_HD="$1" IR=4x tools/run/run.sh build-measure tools/run/route_hd.py > "$2/log" 2>&1; local rc=$?
  cp -R logs/shots "$2/"; cp logs/game.log "$2/"; cp "$1/Hashes.ini" "$2/"
  grep -E "hd [a-z-]+: applied|FAIL|miss" "$2/log" | cut -c1-200; grep -m 1 preloaded "$2/game.log"
  return $rc
}
count work/hd-study logs/hd-count; rc=$?
if [[ " $* " == *" ai "* ]]; then
  ai="$(find "$HOME/RecompWorker" "$HOME/Documents" -maxdepth 6 -type f -name realesrgan-ncnn-vulkan 2>/dev/null | head -1)"
  if [ -z "$ai" ]; then echo "no Real-ESRGAN on this machine: pass 2 not run"; exit $rc; fi
  if [ ! -f work/hd-dual/Hashes.ini ] || [ tools/assets/revolt_hdpack.py -nt work/hd-dual/Hashes.ini ]; then
    rm -rf work/hd-dual; python3 tools/assets/revolt_hdpack.py "$cue" --out work/hd-dual --ai "$(dirname "$ai")" 2>&1 | tail -4
  fi
  cat work/hd-dual/status.txt; du -sh work/hd-study work/hd-dual; count work/hd-dual logs/hd-count/dual || rc=1
  # the interface pages (letters, counters, buttons), to look at what pass 2 made of them
  mkdir -p logs/hd-count/dual/pictures; for c in 6f435917 d277fd4f 875a782a 11626a07 85b5fc68 95c9ef34; do cp work/hd-dual/revolt-texture-replacements/$c-* logs/hd-count/dual/pictures/ 2>/dev/null; done
fi
exit $rc
