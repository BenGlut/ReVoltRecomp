#!/usr/bin/env python3
"""route_state.py save|load: one save state across two starts of the game (an update in between, rule C78).
save: a state at the main menu, slot 0. load: go into the options, load slot 0, the game is at the main menu again."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

step = sys.argv[1]
to_main_menu(); frames(150)
if step == 'save':
    say('save', call('savestate', op='save', slot=0)); frames(150); shot('state-saved')
else:
    downs = 3
    for _ in range(downs): press('DOWN', after=30)
    reach('options', lambda: menu() == OPTIONS, keys='CROSS', limit=30); frames(100)
    say('load', call('savestate', op='load', slot=0)); frames(250); shot('state-loaded')
    if menu() != MAIN: fail(f'the state did not come back: menu {hex(menu())}')
    say('the state of the old version loaded')
report()
