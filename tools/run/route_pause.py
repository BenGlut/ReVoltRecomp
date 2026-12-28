#!/usr/bin/env python3
"""route_pause.py: what Start offers in a race and after its end. A race, Start and its menu read line by line; then the player's car
handed to the game's own driver to the finish (test only), and Start again on the results. Pictures in logs/shots."""
import os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

SIZE, POS, TYPE, CONTROL = 0x12F0, 0x3D0, 0x8, 0x14
def pos(k): return struct.unpack('<3i', ram(CARS + k * SIZE + POS, 12))
def far(a, b): return int(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5 / 65536)
def lines(name):
    press('START', after=100); shot(name); say(name, 'menu', hex(menu()))
    for i in range(3): press('DOWN', after=40); shot(f'{name}-down{i + 1}'); say(name, 'down', i + 1, 'menu', hex(menu()))
    for i in range(3): press('UP', after=40)

to_main_menu(); to_race()
end, moving = time.time() + 120, 0
while time.time() < end and moving < 3:
    a = pos(1); frames(10); b = pos(1)
    moving = moving + 1 if menu() == 0 and 1 < far((a[0], a[2]), (b[0], b[2])) < 2000 else 0
if moving < 3: fail('the race never started')
own = u8(CARS + CONTROL), u8(CARS + TYPE)
call('write_ram', addr=hex(CARS + CONTROL), val='0x2'); call('write_ram', addr=hex(CARS + TYPE), val='0x3')
frames(300); lines('pause'); press('CROSS', after=100); shot('resumed')
where, n = pos(0), 0
while n < 90:
    frames(500); n += 1; p = pos(0); d = far(where, p); where = p
    if n > 3 and d < 10: break
frames(1500)                                                    # the other cars come in too
call('write_ram', addr=hex(CARS + CONTROL), val=hex(own[0])); call('write_ram', addr=hex(CARS + TYPE), val=hex(own[1]))
shot('finished'); lines('end'); press('CROSS', after=300); shot('end-chosen'); say('after the first line of the menu', hex(menu()))
report()
print('PAUSE OK')
