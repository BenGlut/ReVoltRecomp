#!/usr/bin/env python3
"""route_speed.py <label>: what a faster console processor changes (PSX_GUEST_CYCLE_SCALE=1, 2, 3). The first race, the player's car
handed to the game's own driver (test only). The first 30 seconds from the green light are stepped VBlank by VBlank and the different
pictures counted; then the race runs to the finish. Prints new pictures a second, how long each was held, the ground each car covered
in the 30 seconds and the VBlanks from the green light to the finish. The results screen is in logs/shots.
PSX_GUEST_CYCLE_SCALE=2 PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/route_speed.py x2"""
import collections, hashlib, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

SIZE, POS, TYPE, CONTROL, STEPS = 0x12F0, 0x3D0, 0x8, 0x14, 30 * 50
def pos(k): return struct.unpack('<3i', ram(CARS + k * SIZE + POS, 12))
def far(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5 / 65536

to_main_menu(); to_race()
end, moving = time.time() + 120, 0
while time.time() < end and moving < 3:
    a = pos(1); frames(10); b = pos(1)
    moving = moving + 1 if menu() == 0 and 1 < far((a[0], a[2]), (b[0], b[2])) < 2000 else 0
if moving < 3: fail('the race never started')
call('write_ram', addr=hex(CARS + CONTROL), val='0x2'); call('write_ram', addr=hex(CARS + TYPE), val='0x3')
r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 and build-measure): {r}')
pic = f'{OUT}/step.png'; last = None; holds = []; held = 0; where = [pos(k) for k in range(4)]; ground = [0.0] * 4; green = frame()
for at in range(STEPS):
    if not call('step', frames=1, wait=True).get('ok'): fail('no step')
    r = call('screenshot_hires', path=pic)
    if not r.get('ok'): fail(f'no picture {at}: {r}')
    h = hashlib.md5(open(pic, 'rb').read()).digest()
    if h != last and last is not None: holds.append(held); held = 0
    last = h; held += 1
    if at % 50 == 49:
        for k in range(4): p = pos(k); ground[k] += far(where[k], p); where[k] = p
holds.append(held); os.remove(pic); call('continue')
say(f'{sys.argv[1]}: {len(holds) / 30:.1f} new pictures a second; held for (VBlanks: times) {dict(sorted(collections.Counter(holds).items()))}')
say(f'{sys.argv[1]}: ground covered in 30 s by the four cars: {[int(g) for g in ground]}')
w, n, t, f0 = pos(0), 0, time.time(), frame()
while n < 300:                                                # to the finish line
    frames(100); n += 1; p = pos(0); d = far(w, p); w = p
    if n > 3 and d < 3: break
rate = (frame() - f0) / (time.time() - t)
say(f'{sys.argv[1]}: {frame() - green} VBlanks from the green light to the finish (to 2 s), {rate:.1f} VBlanks a second meanwhile')
frames(200); shot(f'results-{sys.argv[1]}')
report()
print('SPEED OK')
