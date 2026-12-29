#!/usr/bin/env python3
"""route_dump.py: the textures drawn on the car screen, written by the engine under <pack>/dumps, to find what an HD pack is missing there.
With GAME_HD=<pack> (run.sh)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

to_main_menu()
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
frames(100)
for x, y in ((896, 0), (928, 0), (896, 52), (768, 388)):
    say(f'uploads at {x},{y}', call('hd_uploads', x=x, y=y).get('uploads'))
say('dump on', call('hd_textures', dump=1).get('ok'))
for _ in range(3): press('RIGHT', after=60)
frames(60); say('dumped', call('hd_textures', dump=0))
report()
