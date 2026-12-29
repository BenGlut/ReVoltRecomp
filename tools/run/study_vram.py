#!/usr/bin/env python3
"""study_vram.py: the whole video memory at the main menu, on the car and track screens and in a race, in logs/ram/vram-<name>.bin
(1024 x 512 words). Read offline to find where each texture file of the disc lands, which is what an HD pack is keyed on."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

def vram(name):
    rows = [bytearray() for _ in range(512)]
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            h = call('vram_peek', x=x, y=y, w=128, h=128)['hex']          # four hex digits a word, row after row
            for r in range(128):
                rows[y + r] += b''.join(int(h[i:i + 4], 16).to_bytes(2, 'little') for i in range(r * 512, r * 512 + 512, 4))
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    open(f'{W}/logs/ram/vram-{name}.bin', 'wb').write(b''.join(rows))
    shot(name); say('video memory', name)

if os.environ.get('RV_ONLY') == 'language':                                 # the boot program's screen, before the game
    for p in (1, 2): put(p)
    frames(1100); vram('language')
    report(); sys.exit(0)
to_main_menu()
frames(100); vram('menu')
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
frames(200); vram('car')
reach('track', lambda: menu() == TRACK, keys='CROSS', limit=60, patience=150)
frames(200); vram('track')
reach('summary', lambda: menu() == SUMMARY, keys='CROSS', limit=60, patience=150)
press('CROSS'); frames(1500); vram('race')
report()
