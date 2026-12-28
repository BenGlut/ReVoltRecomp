#!/usr/bin/env python3
"""route_race.py: a whole single race (Toys in the Hood 1, three laps, 4 cars) to the results screen, with the speed and the sound every ten
seconds. Nobody steers: at the green light the player's car is handed to the game's own driver by writing its two type fields (test only).
Fails on code that nobody translated, or when the car has not finished after ten minutes."""
import os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

SIZE, POS = 0x12F0, 0x3D0                            # car structures (CARS, per language); position: three words, 16.16
TYPE, CONTROL = 0x8, 0x14                            # player type 1 = local, 3 = CPU; control type 1 = pad, 2 = CPU
def pos(k): return struct.unpack('<3i', ram(CARS + k * SIZE + POS, 12))
def far(a, b): return int(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5 / 65536)

to_main_menu()
to_race()
end = time.time() + 120
while time.time() < end:                             # the green light: the first CPU car moves
    a = pos(1); frames(25)
    if menu() == 0 and 1 < far(a, pos(1)) < 2000: break
else: fail('the race never started')
frames(100)
call('write_ram', addr=hex(CARS + CONTROL), val='0x2'); call('write_ram', addr=hex(CARS + TYPE), val='0x3')
t0, f0, last, finished = time.time(), frame(), pos(0), False
for n in range(60):                                  # the computer driver does not take the same time each run
    frames(500)
    p = pos(0); d = far(last, p); last = p; a = call('audio_stats'); shot(f'race-{n:02d}')
    say(f'{(frame() - f0) / (time.time() - t0):.2f} VBlanks/s, car moved {d}, underruns', a.get('out', {}).get('underruns'),
        'host', [t['audible'] for t in a['taps'] if t['name'] == 'host'])
    if n > 15 and d < 10: finished = True; break
if not finished: fail('the car did not finish')
report()
