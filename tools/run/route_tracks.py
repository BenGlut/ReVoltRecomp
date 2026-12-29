#!/usr/bin/env python3
"""route_tracks.py: one track opened in a race, the RV_TRACK-th one to the right on the track screen (0 = the first), and what the HD pack
replaced there. Test only: the lock of every track record (+0x24, filled from the progress) is cleared on the track screen, so that a new
memory card opens all thirteen. English only.
With GAME_HD=<pack> IR=4x (run.sh)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

RECORDS, STEP, LOCK = 0x8009dd10, 0x30, 0x24
n = int(os.environ.get('RV_TRACK', 0))
to_main_menu()
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START'),
                           ('track', TRACK, 'CROSS')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
for k in range(13): call('write_ram', addr=hex(RECORDS + k * STEP + LOCK), val='0x0')
for _ in range(n): press('RIGHT', after=60)
frames(60); call('screenshot_hires', path=f'{OUT}/track-{n:02d}-menu.png')
reach('summary', lambda: menu() == SUMMARY, keys='CROSS', limit=60, patience=150)
press('CROSS'); frames(1000)
a = call('hd_textures'); frames(200); b = call('hd_textures')
q, m, ap = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
say(f'track {n}: applied {ap} matched {m} of {q} draws', f'({100 * ap / q:.1f} %)' if q else '')
if not call('screenshot_hires', path=f'{OUT}/track-{n:02d}-race.png').get('ok'): fail('no picture')
if menu() != 0: fail('no race: still in a menu')
report()
