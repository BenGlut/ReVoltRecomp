#!/usr/bin/env python3
"""route_tracks.py: one track opened in a race, the RV_TRACK-th of the track table (0 = the first), and what the HD pack replaced there.
Test only: the number of the selected track is written on the summary screen, so that a new memory card, which locks nine of the thirteen
tracks on the track screen, opens each of them. English only. With GAME_HD=<pack> IR=4x (run.sh)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

CHOSEN = 0x801046a0                            # the track chosen in the menus
SELECTED = 0x80111dfc                          # the track the race loads: the game copies CHOSEN there when it starts
n = int(os.environ.get('RV_TRACK', 0))
to_main_menu()
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START'),
                           ('track', TRACK, 'CROSS')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
reach('summary', lambda: menu() == SUMMARY, keys='CROSS', limit=60, patience=150)
call('write_ram', addr=hex(CHOSEN), val=hex(n)); frames(60)
call('screenshot_hires', path=f'{OUT}/track-{n:02d}-menu.png')
press('CROSS'); frames(1000)
if u32(SELECTED) != n: fail('the selected track did not stay')
a = call('hd_textures'); frames(200); b = call('hd_textures')
q, m, ap = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
say(f'track {n}: applied {ap} matched {m} of {q} draws', f'({100 * ap / q:.1f} %)' if q else '')
if not call('screenshot_hires', path=f'{OUT}/track-{n:02d}-race.png').get('ok'): fail('no picture')
if menu() != 0: fail('no race: still in a menu')
report()
