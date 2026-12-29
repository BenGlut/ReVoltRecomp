#!/usr/bin/env python3
"""route_hd_lang.py: what the HD pack replaces at the start (the language menu) and in the main menu of the RV_LANG language (rule C29).
With GAME_HD=<pack> IR=4x (run.sh)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

def count(name):
    a = call('hd_textures'); frames(100); b = call('hd_textures')
    q, m, ap = (b[k] - a[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
    say(f'hd {LANG} {name}: applied {ap} matched {m} of {q} draws', f'({100 * ap / q:.1f} %)' if q else '')
    if not call('screenshot_hires', path=f'{OUT}/lang-{LANG}-{name}.png').get('ok'): fail('no picture')

for p in (1, 2): put(p)
frames(1100); count('start')
for _ in range(abs(FLAGS[LANG])): press('RIGHT' if FLAGS[LANG] > 0 else 'LEFT', after=60)
press('START'); frames(900)
reach('main-menu', lambda: menu() == MAIN, keys='CROSS', limit=120, patience=200)
frames(60); count('menu')
report()
