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
    for x, y in ((640, 0), (704, 0), (768, 0), (896, 0), (640, 256), (896, 256)):     # what the game sent to these pages, newest first
        u = call('hd_uploads', x=x, y=y).get('uploads') or []
        say(f'hd {name} uploads at {x},{y}:', len(u), u[:3])

def diagnose(name):
    """What the engine remembers of the uploads, anywhere in the video memory, and what could make it forget them."""
    g = call('gpu_state'); say(name, 'draw area', g.get('draw_area'), 'copies', g.get('gp0_copy'), 'fills', g.get('gp0_fill'))
    seen = {}
    for y in range(0, 512, 32):
        for x in range(0, 1024, 32):
            for u in call('hd_uploads', x=x, y=y).get('uploads') or []: seen[u['serial']] = u
    say(name, 'uploads remembered', len(seen), [(u['rect'], u['hash'], u['in_pack']) for u in list(seen.values())[:8]])
    a0 = call('a0_history').get('uploads') or []                                      # what the game itself sent to the video memory
    rects = {}
    for u in a0:
        if u['x'] >= 640: rects.setdefault((u['x'], u['y'], u['w'], u['h']), u['frame'])
    say(name, 'sends', len(a0), 'to the texture pages', len(rects), sorted(rects.items(), key=lambda r: r[1])[-24:])

to_main_menu()
diagnose('main')
count('main')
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
