#!/bin/bash
# save_job.sh: the save route, with a restart of the game between writing and loading. A new card at the start.
cd "$(dirname "$0")/../.." || exit 1
rm -rf saves-test logs/save-write logs/save-load
tools/run/run.sh build-release tools/run/route_save.py write || exit 1
cp -R logs/shots logs/save-write; ls -l saves-test
tools/run/run.sh build-release tools/run/route_save.py load; rc=$?
cp -R logs/shots logs/save-load; ls -l saves-test; exit $rc
