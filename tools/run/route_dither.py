#!/usr/bin/env python3
"""route_dither.py: the same picture in the console's three dithering modes (rule C92), on the car screen and in a paused race of the
RV_TRACK-th track. With GAME_HD=<pack> IR=4x (run.sh). English only."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

CHOSEN = 0x801046a0
n = int(os.environ.get('RV_TRACK', 0))
def three(name):
    for mode in (0, 1, 2):
        say(name, call('dithering', mode=mode)); frames(30)
        if not call('screenshot_hires', path=f'{OUT}/dither-{n:02d}-{name}-{mode}.png').get('ok'): fail('no picture')
    call('dithering', mode=1); frames(10)

to_main_menu()
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
three('car')
reach('track', lambda: menu() == TRACK, keys='CROSS', limit=60, patience=150)
reach('summary', lambda: menu() == SUMMARY, keys='CROSS', limit=60, patience=150)
call('write_ram', addr=hex(CHOSEN), val=hex(n)); frames(60)
press('CROSS'); frames(1000)
press('START', after=100)
three('race')
report()
