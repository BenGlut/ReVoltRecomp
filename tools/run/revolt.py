#!/usr/bin/env python3
"""revolt.py: what this game's routes share. Each language of the European disc is a program of its own with its own addresses (rule C44):
RV_LANG = E (default), F, G, S or I picks the table and the flag in the boot program's language menu. The English values were read from memory
dumps of each screen; the other four come from tools/run/addresses.py. MENU holds the address of the menu shown."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

ADDRESSES = {
    'E': dict(MENU=0x800a32b0, MAIN=0x8009bc90, SELECT_RACE=0x8009be90, MODE=0x8009bdbc, NAME=0x8009c014, CAR=0x8009c064, TRACK=0x8009c104, SUMMARY=0x8009c228, OPTIONS=0x8009c278, GAMESET=0x8009c34c, LOADSAVE=0x800a4214, CONFIRM=0x8009cb8c, CARS=0x800b86b0),
    'F': dict(MENU=0x800a32e0, MAIN=0x8009bcc0, SELECT_RACE=0x8009bec0, MODE=0x8009bdec, NAME=0x8009c044, CAR=0x8009c094, TRACK=0x8009c134, SUMMARY=0x8009c258, OPTIONS=0x8009c2a8, GAMESET=0x8009c37c, LOADSAVE=0x800a4244, CONFIRM=0x8009cbbc, CARS=0x800b8910),
    'G': dict(MENU=0x800a33c0, MAIN=0x8009bda0, SELECT_RACE=0x8009bfa0, MODE=0x8009becc, NAME=0x8009c124, CAR=0x8009c174, TRACK=0x8009c214, SUMMARY=0x8009c338, OPTIONS=0x8009c388, GAMESET=0x8009c45c, LOADSAVE=0x800a4324, CONFIRM=0x8009cc9c, CARS=0x800b8b40),
    'I': dict(MENU=0x800a32e0, MAIN=0x8009bcc0, SELECT_RACE=0x8009bec0, MODE=0x8009bdec, NAME=0x8009c044, CAR=0x8009c094, TRACK=0x8009c134, SUMMARY=0x8009c258, OPTIONS=0x8009c2a8, GAMESET=0x8009c37c, LOADSAVE=0x800a4244, CONFIRM=0x8009cbbc, CARS=0x800b8a20),
    'S': dict(MENU=0x800a32e0, MAIN=0x8009bcc0, SELECT_RACE=0x8009bec0, MODE=0x8009bdec, NAME=0x8009c044, CAR=0x8009c094, TRACK=0x8009c134, SUMMARY=0x8009c258, OPTIONS=0x8009c2a8, GAMESET=0x8009c37c, LOADSAVE=0x800a4244, CONFIRM=0x8009cbbc, CARS=0x800b89d0),
}
LANG = os.environ.get('RV_LANG', 'E')
FLAGS = dict(E=0, I=1, S=2, F=-1, G=-2)              # presses from the English flag: RIGHT when positive, LEFT when negative; the row does not wrap
globals().update(ADDRESSES[LANG])

def menu(): return u32(MENU)
def dump(name):
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        f.write(b''.join(ram(0x80000000 + a, 0x1000) for a in range(0, 0x200000, 0x1000)))

def to_main_menu():
    """Power on -> the language in the language menu -> "no save data" -> main menu."""
    for p in (1, 2): put(p)
    frames(1100)
    for _ in range(abs(FLAGS[LANG])): press('RIGHT' if FLAGS[LANG] > 0 else 'LEFT', after=60)
    shot('language'); press('START')
    frames(900)                                                              # the game program is loading: no picture is shown
    reach('main-menu', lambda: menu() == MAIN, keys='CROSS', limit=120, patience=200)

def to_race():
    """Main menu -> Single Race, Console mode, default name, car and track -> the race is loading."""
    for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START'),
                               ('track', TRACK, 'CROSS'), ('summary', SUMMARY, 'CROSS')):
        reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
    press('CROSS')
