#!/usr/bin/env python3
"""route_options.py: a picture of the Options menu and of each of its screens (the controller settings are one of them), for the README's controls."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

def look(name, wait=150): frames(wait); shot(name); say(name, 'menu', hex(menu()))

to_main_menu()
for _ in range(3): press('DOWN', after=30)
reach('options', lambda: menu() == OPTIONS, keys='CROSS', limit=30)
look('options')
for item in range(3):                                   # the fourth line, View Credits, does not come back with Triangle
    for _ in range(item): press('DOWN', after=30)
    press('CROSS'); look(f'option-{item}')
    reach('options', lambda: menu() == OPTIONS, keys='TRIANGLE', limit=40, patience=100)
    for _ in range(item): press('UP', after=30)
report()
