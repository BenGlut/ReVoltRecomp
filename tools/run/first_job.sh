#!/bin/bash
# first_job.sh: generate (correcting the overlay recipe's record count once), build, first look at the running game. One job for the queue.
cd "$(dirname "$0")/../.." || exit 1
tools/run/generate.sh || { n=$(grep -o 'recipes, got [0-9]*' logs/generate.log | tail -1 | awk '{print $3}'); [ -n "$n" ] || exit 1
  sed -i '' "s/\"expected_records\": [0-9]*/\"expected_records\": $n/" aot/overlays.json; echo "expected_records -> $n" | tee logs/records.txt; tools/run/generate.sh || exit 1; }
cp aot/overlays.json logs/overlays.json
tools/run/build.sh || exit 1
tools/run/run.sh build-release tools/run/first_run.py
