#!/usr/bin/env python3
"""route_dithermode.py: the dithering mode the game starts with (0 off, 1 on, 2 fine), from game.toml and the player's settings."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

to_main_menu()
mode = call('dithering').get('mode'); say('dithering mode', mode)
if mode != 0: fail('not off')
report()
