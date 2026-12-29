#!/usr/bin/env python3
"""route_take.py state|hd|original <folder>: 20 seconds of the first race, the same play with and without the HD textures, for the site.
state: to the green light, the car handed to the game's own driver (test only), a save state in slot 1.
hd, original: that state loaded, then every picture of the next 20 s (hd/, original/), the car's place at each, and for hd the sound.
IR=4x PSX_X_DEBUG_PAUSE=1, and GAME_HD=<pack> for state and hd (run.sh)."""
import json, os, struct, sys, time, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

SIZE, POS, TYPE, CONTROL, NEED = 0x12F0, 0x3D0, 0x8, 0x14, 20 * 50
step_, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
os.makedirs(f'{OUT}/{step_}', exist_ok=True)
def pos(k): return struct.unpack('<3i', ram(CARS + k * SIZE + POS, 12))
def far(a, b): return int(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5 / 65536)

for p in (1, 2): put(p)
to_main_menu()
if step_ == 'state':
    for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START'),
                               ('track', TRACK, 'CROSS'), ('summary', SUMMARY, 'CROSS')):
        reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
    press('CROSS')
    end, moving = time.time() + 120, 0
    while time.time() < end and moving < 3:                   # the green light: the first computer car drives
        a = pos(1); frames(10); b = pos(1)
        moving = moving + 1 if menu() == 0 and 1 < far((a[0], a[2]), (b[0], b[2])) < 2000 else 0
    if moving < 3: fail('the race never started')
    call('write_ram', addr=hex(CARS + CONTROL), val='0x2'); call('write_ram', addr=hex(CARS + TYPE), val='0x3'); frames(5)
    say('state', call('savestate', op='save', slot=1)); frames(150); report(); sys.exit(0)

def tap():
    r = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)
    if not r.get('ok'): fail(f'no sound capture in this build: {r}')
    return r['tap_total']

r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
say('load', call('savestate', op='load', slot=1))
for _ in range(3):
    if not call('step', frames=1, wait=True).get('ok'): fail('no step')
say('dithering', call('dithering', mode=0 if step_ == 'hd' else 1).get('mode'))
before = call('hd_textures'); first = tap(); places = []
for at in range(NEED):
    if not call('step', frames=1, wait=True).get('ok'): fail('no step')
    r = call('screenshot_hires', path=f'{OUT}/{step_}/f{at:04d}.png')
    if not r.get('ok'): fail(f'no picture {at}: {r}')
    places.append(pos(0))
    if at % 250 == 249: say(step_, 'picture', at + 1, 'screen', hex(menu()))
after = call('hd_textures'); last = tap()
q, ap = (after[k] - before[k] for k in ('draw_queries', 'applied_draws'))
if step_ == 'hd':
    r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(first), count=str(last - first))
    if not r.get('ok'): fail(f'no sound: {r}')
call('continue'); os.remove(f'{OUT}/one.wav')
gone = sum(far(places[i], places[i + 50]) for i in range(0, NEED - 50, 50))
json.dump(dict(places=places, share=round(100 * ap / q, 1) if q else 0, seconds=(last - first) / 44100, gone=gone,
               miss=call('dispatch_stats').get('miss_total')), open(f'{OUT}/{step_}.json', 'w'))
say('HD share of the draws', round(100 * ap / q, 1) if q else 0, 'car drove', gone)
report()
if gone < 100: fail('the car did not drive')
