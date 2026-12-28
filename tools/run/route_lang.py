#!/usr/bin/env python3
"""route_lang.py: with RV_LANG=F, G, S or I: the flag in the language menu, the main menu of that language's program, a single race with the
default choices, a few seconds of it. Every menu is checked in memory; fails on code that nobody translated. Pictures of each screen."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

to_main_menu()
to_race()
frames(800); shot(f'race-{LANG}-1')
frames(800); shot(f'race-{LANG}-2')
report()
