#!/bin/bash
# update_job.sh prepare <old kit zip> <new kit zip> [x,y of the HD switch in the old one] | oldhd "x,y" | after | update "x,y x,y" | hd "x,y": rules C83 and C78, on one machine, in remote/update.
#   prepare  the old kit set up as a new player does, a save on the memory card and a save state, the new zip over it, a picture of its window
#   update   "Check tools" and "Generate & rebuild" at the places given, then the save and the state of the old version; pictures of the Mods page
#   hd       the HD switch turned on at the place given, PLAY, the HD drawings counted, then five minutes of races on the real sound device, muted
cd "$(dirname "$0")/../.." || exit 1
K=remote/update; L=logs/update; P=tools/run/player.sh
keep() { mkdir -p "$L/$1"; cp logs/player/*.png logs/player/*.log logs/shots/*.png "$L/$1" 2>/dev/null; return 0; }
case "$1" in
prepare)
  rm -rf "$K" "$L" logs/player; mkdir -p "$L"
  "$P" "$2" "$K" setup; c=$?; keep old-setup; [ $c = 0 ] || exit 1
  "$P" "$2" "$K" play save write; c=$?; keep old-save; [ $c = 0 ] || exit 1
  "$P" "$2" "$K" play state save; c=$?; keep old-state; [ $c = 0 ] || exit 1
  [ -z "$4" ] || "$0" oldhd "$4" || exit 1        # before the new zip: its pack tool must not be there yet
  cp "$3" remote/new.zip
  rm -rf logs/player; SETUP_CLICKS=none "$P" remote/new.zip "$K" update; c=$?; keep probe; exit $c ;;
oldhd)    # before the update: the HD switch turned on in the old version, so that the new one has a pack to make again
  rm -rf logs/player
  PLAY_SCRIPT="wait:120;view:mods;wait:90;mod-select:${MOD:-1};wait:90;click:$2;wait:600;wait-ready;wait:90;shot:$PWD/$L/hd-old.png;play" \
    "$P" - "$K" play hd; c=$?; keep old-hd
  grep -h -m1 "version=" "$K"/build-release/mods/texture-packs/SLES-01973-dualpass/Hashes.ini
  cp "$K/build-release/settings.toml" "$L/settings.before" 2>/dev/null; exit $c ;;
after)    # after the update, nothing touched in the launcher: PLAY, the HD drawings counted, the pack's version, the dithering the game starts with
  rm -rf logs/player; "$P" - "$K" play hd; c=$?; keep new-hd
  grep -h -m1 "version=" "$K"/build-release/mods/texture-packs/SLES-01973-dualpass/Hashes.ini
  "$P" - "$K" play dithermode; d=$?; keep new-dither
  diff "$L/settings.before" "$K/build-release/settings.toml"; echo "hd=$c dithering_off=$d"; exit $((c + d)) ;;
update)
  rm -rf logs/player; SETUP_CLICKS="$2" "$P" remote/new.zip "$K" update; c=$?; keep update; [ $c = 0 ] || exit 1
  grep -h "codegen_setup:" logs/player/setup.log | head -2
  echo "built version: $(cat "$K/build-release/psx_game_version.txt")"; [ "$(cat "$K/build-release/psx_game_version.txt")" = "$(cat "$K/VERSION")" ] || exit 1
  "$P" - "$K" play save load; c=$?; keep new-save; [ $c = 0 ] || exit 1
  "$P" - "$K" play state load; keep new-state
  PLAY_SCRIPT="wait:120;view:mods;wait:90;shot:$PWD/$L/mods1.png;mod-select:1;wait:90;shot:$PWD/$L/mods2.png;play" "$P" - "$K" play state save > "$L/mods.log" 2>&1
  ls "$L" ;;
hd)
  rm -rf logs/player
  PLAY_SCRIPT="wait:120;view:mods;wait:90;mod-select:${MOD:-1};wait:90;click:$2;wait:600;shot:$PWD/$L/hd-making.png;wait-ready;wait:90;shot:$PWD/$L/hd-ready.png;play" \
    "$P" - "$K" play hd; c=$?; keep hd
  head -5 "$K"/build-release/mods/texture-packs/SLES-01973-dualpass/Hashes.ini; [ $c = 0 ] || exit 1
  exec "$0" soak ;;
soak)     # the dummy sound device (rule C46: on a mini driven from afar the real one reads nothing), at the game's own volume
  rm -rf logs/player; [ -f "$K/build-release/settings.toml" ] && sed -i '' '/^volume = 0$/d' "$K/build-release/settings.toml"
  "$P" - "$K" play soak "${2:-8}"; c=$?; keep soak; exit $c ;;
*) sed -n 2,6p "$0"; exit 2 ;;
esac
