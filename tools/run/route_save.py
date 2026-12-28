#!/usr/bin/env python3
"""route_save.py write|load: the save of the game's settings on the memory card, in two runs of the game (rule: quit between).
write: Number of Cars from 4 to 3 in Game Settings, then Load / Save, Save Settings, Yes. load: the value after a new start, then set to 2 by hand,
then Load Settings, Yes, and the value again (3 = read from the card). A picture of each step; the Game Settings memory is dumped to compare."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

OPTIONS, LOADSAVE, CONFIRM = 0x8009C278, 0x800A4214, 0x8009CB8C
def look(name, wait=150): frames(wait); shot(name); say(name, 'menu', hex(menu()))
def downs(n):
    for _ in range(n): press('DOWN', after=30)

def game_settings():
    """From the main menu (cursor on Start Race or on Options) into Game Settings."""
    reach('options', lambda: menu() == OPTIONS, keys='CROSS', limit=30)
    press('CROSS'); frames(150)

def back_to_main(): reach('main', lambda: menu() == MAIN, keys='TRIANGLE', limit=40, patience=100)

def load_save(down):
    """From the main menu with the cursor on Options: Load / Save, item `down`, Yes."""
    press('DOWN', after=30); reach('loadsave', lambda: menu() == LOADSAVE, keys='CROSS', limit=30)
    downs(down); press('CROSS'); look('confirm'); press('LEFT', after=30); press('CROSS'); look('card', 400); look('card-later', 300)
    press('CROSS', after=60)                                                    # the OK of "saved" / "loaded"

step = sys.argv[1]
to_main_menu()
look('main')
downs(3); game_settings()
look(f'{step}-settings'); dump(f'{step}-settings')
if step == 'write':
    press('LEFT', after=30); look('write-changed'); dump('write-changed')
    back_to_main(); load_save(1)
else:
    press('LEFT', after=30); press('LEFT', after=30); look('load-changed-back'); dump('load-changed-back')
    back_to_main(); load_save(0)
    back_to_main(); press('UP', after=30); game_settings(); look('load-loaded'); dump('load-loaded')
report()
