#!/usr/bin/env python3
"""route_hd.py: how much of what the game draws comes from the HD pack, screen after screen (rule C29). With GAME_HD=<pack> IR=4x (run.sh).
Screens: the language menu's successor (main menu), the car and the track screens, then three moments of a race. Fails when nothing is applied."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

total = 0
def count(name, span=100):
    global total
    frames(60); a = call('hd_textures'); frames(span); b = call('hd_textures')
    q, m, ap = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
    total += ap
    say(f'hd {name}: applied {ap} matched {m} of {q} draws', f'({100 * ap / q:.1f} %)' if q else '', b.get('diagnostic') or '')
    if not call('screenshot_hires', path=f'{OUT}/hd-{name}.png').get('ok'): fail('no picture')

to_main_menu()
count('main')
say('uploads at 704,256 in the menu:', call('hd_uploads', x=752, y=340))
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
count('car')
reach('track', lambda: menu() == TRACK, keys='CROSS', limit=60, patience=150)
count('track')
reach('summary', lambda: menu() == SUMMARY, keys='CROSS', limit=60, patience=150)
press('CROSS'); frames(800)
count('race-start'); frames(400); count('race')
if total == 0: fail('no draw was made with a picture of the pack')
report()
