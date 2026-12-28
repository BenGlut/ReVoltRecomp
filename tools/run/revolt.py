#!/usr/bin/env python3
"""revolt.py: what this game's routes share. Addresses are those of GAMEE.EXE, the English program of the European disc (rule C44: the other
languages have their own). MENU holds the address of the menu shown; the values were read from memory dumps of each screen (tools/run/explore.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

MENU = 0x800A32B0
MAIN, SELECT_RACE, MODE, NAME, CAR, TRACK, SUMMARY = (0x8009BC90, 0x8009BE90, 0x8009BDBC, 0x8009C014, 0x8009C064, 0x8009C104, 0x8009C228)

def menu(): return u32(MENU)
def dump(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        f.write(b''.join(ram(0x80000000 + a, 0x1000) for a in range(0, 0x200000, 0x1000)))

def to_main_menu():
    """Power on -> English in the language menu -> "no save data" -> main menu."""
    for p in (1, 2): put(p)
    frames(1100); shot('language'); press('START')
    frames(900)                                                              # the game program is loading: no picture is shown
    reach('main-menu', lambda: menu() == MAIN, keys='CROSS', limit=120, patience=200)

def to_race():
    """Main menu -> Single Race, Console mode, default name, car and track -> the race is loading."""
    for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START'),
                               ('track', TRACK, 'CROSS'), ('summary', SUMMARY, 'CROSS')):
        reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
    press('CROSS')
