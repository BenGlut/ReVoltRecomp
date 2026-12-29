#!/usr/bin/env python3
"""route_dump.py: every block the game uploads under the car cards while the cars are gone through, to know what an HD pack is keyed on there."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

to_main_menu()
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
frames(100)
seen = set()
def look(step):
    for x, y in ((896, 0), (896, 200), (896, 256), (896, 450)):
        for u in call('hd_uploads', x=x, y=y).get('uploads', []):
            k = u['hash'], u['w'], u['h'], tuple(u['rect']), tuple(u['src'])
            if k not in seen: seen.add(k); say(f'step {step} at {x},{y}:', *k)
look(0)
for i in range(1, 46):
    press('RIGHT', after=40); look(i)
    if i % 12 == 0: call('screenshot', path=f'{OUT}/car-{i:02d}.png')
report()
