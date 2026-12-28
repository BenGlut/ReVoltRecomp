#!/usr/bin/env python3
"""explore.py "<steps>": a first way through the game with fixed waits, to learn its memory; a route that waits on the memory replaces it.
Steps: a number = wait that many frames; KEY or KEY+KEY[:frames held] = press on pad 1; hold=KEY / hold= = keep a button down;
shot:<name>; ram:<name> (the 2 MB of memory in logs/ram, this computer only); wav:<name>; info."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

os.makedirs(f'{W}/logs/ram', exist_ok=True)
held = ''
for p in (1, 2): put(p)
for s in sys.argv[1].split():
    if s.isdigit():
        frames(int(s))
    elif s.startswith('shot:'):
        shot(s[5:])
    elif s.startswith('ram:'):
        with open(f'{W}/logs/ram/{s[4:]}.bin', 'wb') as f:
            f.write(b''.join(ram(0x80000000 + a, 0x1000) for a in range(0, 0x200000, 0x1000)))
        shot(s[4:])
    elif s.startswith('hold='):
        held = s[5:]; put(1, held)
    elif s.startswith('wav:'):
        print(call('audio_wav', path=f'{W}/logs/{s[4:]}.wav'))
    elif s == 'info':
        print(call('audio_stats')); print(call('cdrom_state'))
    else:
        keys, _, n = s.partition(':')
        put(1, '+'.join(filter(None, (held, keys)))); frames(int(n or 6)); put(1, held); frames(20)
    print(s, 'frame', frame(), flush=True)
report()
