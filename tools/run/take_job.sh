#!/bin/bash
# take_job.sh <folder>: the HD film take of the site in <folder> (hd/, original/, stills/, sound.wav, take.txt). Needs work/hd-dual and build-measure.
cd "$(dirname "$0")/../.." || exit 1
D="$1"; L=logs/take; rm -rf "$D" "$L"; mkdir -p "$D/stills" "$L"; rm -rf saves-test
export IR=4x PSX_X_DEBUG_PAUSE=1
GAME_HD=work/hd-dual tools/run/run.sh build-measure tools/run/route_take.py state "$D" > $L/state.log 2>&1 || exit 1
# each play's pictures to JPEG before the next: a thousand PNG at 4x take 7 GB
jpg() {
  ls "$D/$s"/*.png | xargs -P 8 -I{} sh -c 'sips -s format jpeg -s formatOptions 92 "$1" --out "${1%.png}.jpg" > /dev/null && rm "$1"' _ {}
  for n in 0100 0450 0900; do cp "$D/$s/f$n.jpg" "$D/stills/$s-f$n.jpg"; done
}
GAME_HD=work/hd-dual tools/run/run.sh build-measure tools/run/route_take.py hd "$D" > $L/hd.log 2>&1 || exit 1
s=hd; jpg
tools/run/run.sh build-measure tools/run/route_take.py original "$D" > $L/original.log 2>&1 || exit 1
s=original; jpg
cp "$D/sound.wav" "$D/site-sound.wav"
python3 -I - "$D" <<'P'
import json, struct, sys, wave
D = sys.argv[1]; a, b = (json.load(open(f'{D}/{n}.json')) for n in ('hd', 'original'))
apart = max(int(sum((x - y) ** 2 for x, y in zip(p, q)) ** 0.5 / 65536) for p, q in zip(a['places'], b['places']))
w = wave.open(f'{D}/sound.wav'); pcm = w.readframes(w.getnframes()); holes = sum(1 for i in range(0, len(pcm) - 1764, 1764) if not any(pcm[i:i + 1764]))
j = open(f'{D}/hd/f0000.jpg', 'rb').read(); at = 2
while j[at + 1] not in (0xc0, 0xc2): at += 2 + struct.unpack('>H', j[at + 2:at + 4])[0]
h, wd = struct.unpack('>HH', j[at + 5:at + 9])
open(f'{D}/take.txt', 'w').write(f'''Re-Volt (Europe) on macOS, English
pictures: 1000 with the HD textures (hd/) and 1000 with the original ones (original/), 50 a second, {wd}x{h}, internal resolution 4x
the same race from the same save state: the car is at most {apart} units from its place in the other play at the same picture
HD share of the draws: {a['share']}% in the HD play, {b['share']}% in the other
dithering: off in the HD play (0.3.0's default), on, the console's own, in the other
a single race on Toys in the Hood 1, from the green light; the player's car was driven by the game's own driver (written in memory), not by a person
sound: 44100 Hz stereo, {a['seconds']:.2f} s, of the HD play; {holes} hundredths of a second are pure silence
stills/ holds pictures f0100, f0450, f0900 of both plays
unknown dispatches: {a['miss']}
''')
print(open(f'{D}/take.txt').read())
P
rm -f "$D"/hd.json "$D"/original.json; du -sh "$D"
