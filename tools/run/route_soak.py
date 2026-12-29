#!/usr/bin/env python3
"""route_soak.py <minutes>: single races one after another for <minutes>, at the game's own speed, the player's car handed to the game's own
driver at each green light (test only), then restarted with Start, Restart Race. Every ten seconds: VBlanks a second, what the sound device read, sound gaps, memory of the game. At the
end: the figures. Fails on a sound gap, a slow ten seconds, unknown code, or a game that stops answering."""
import os, struct, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

SIZE, POS, TYPE, CONTROL = 0x12F0, 0x3D0, 0x8, 0x14
END = time.time() + 60 * float(sys.argv[1] if len(sys.argv) > 1 else 30)
pid = subprocess.check_output(['lsof', '-t', f"-iTCP:{os.environ.get('PORT', 4471)}", '-sTCP:LISTEN'], text=True).split()[0]
def pos(k): return struct.unpack('<3i', ram(CARS + k * SIZE + POS, 12))
def far(a, b): return int(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5 / 65536)
def memory(): return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024

rows = []; last = None
def measure(n=500):
    """n VBlanks of the game, their speed and what the sound did meanwhile."""
    global last
    t, f = time.time(), frame()
    if last is None: a = call('audio_stats'); last = (a.get('out', {}).get('underruns', 0), a['taps'][-1]['audible'])
    frames(n)
    rate = (frame() - f) / (time.time() - t); a = call('audio_stats')
    now = (a.get('out', {}).get('underruns', 0), a['taps'][-1]['audible'])
    rows.append((rate, now[0] - last[0], now[1] - last[1], memory()))
    last = now

to_main_menu()
races, grid = 0, None
to_race()
read0, t0 = call('audio_stats')['taps'][-1]['frames'], time.time()     # rule C46: a gap count says nothing unless the device read the sound
while time.time() < END:
    end = time.time() + 120
    while time.time() < end:                                 # the green light: the first computer car moves
        a = pos(1); frames(25)
        if menu() == 0 and 1 < far(a, pos(1)) < 2000: break
    else: fail('the race never started')
    frames(100)
    grid = grid or pos(0)                                    # where the player's car starts a race
    own = u8(CARS + CONTROL), u8(CARS + TYPE)
    call('write_ram', addr=hex(CARS + CONTROL), val='0x2'); call('write_ram', addr=hex(CARS + TYPE), val='0x3')
    where, n = pos(0), 0
    while time.time() < END:
        measure(); n += 1; p = pos(0); d = far(where, p); where = p
        r = rows[-1]; say(f'race {races + 1}: {r[0]:.2f} VBlanks/s, gaps {r[1]}, device read {r[2]}, {r[3]} MB, car moved {d}')
        if (n > 15 and d < 10) or n > 70: break
    races += 1; shot(f'soak-results-{races}')
    call('write_ram', addr=hex(CARS + CONTROL), val=hex(own[0])); call('write_ram', addr=hex(CARS + TYPE), val=hex(own[1]))   # the pad is the player's again
    if time.time() >= END: break
    press('START', after=100); press('DOWN', after=40); press('CROSS', after=80)        # the pause menu's second line: Restart Race
    press('LEFT', after=40); shot(f'restart-{races}'); press('CROSS', after=50)          # "Really Restart?" stands on No
    for again in range(40):                                  # until the car is back on the grid
        frames(50)
        if far(grid, pos(0)) < 30: break
    else: fail('the race never started again')
rates = [r[0] for r in rows[1:]]
print(f'SOAK: {len(rows) * 10 // 60} min of play, {races} races, VBlanks/s {min(rates):.2f} to {max(rates):.2f}, sound gaps {sum(r[1] for r in rows)}, '
      f'device read {sum(r[2] for r in rows)} frames, memory {rows[1][3]} to {rows[-1][3]} MB')
a = call('audio_stats')
out = a.get('out', {})
print(f"sound device: read {(a['taps'][-1]['frames'] - read0) / 44100:.0f} s of sound in {time.time() - t0:.0f} s, active {out.get('active')}, mode {out.get('mode')}, underruns {out.get('underruns')}")
print('sound taps: ' + ', '.join(f"{t['name']} {t['audible']} audible frames of {t['frames']}, peak {t['peak']}" for t in a['taps']))
report()
if not a['taps'][1]['audible']: fail('no music from the disc was heard')
if min(rates) < 49.0: fail('a slow ten seconds')
if sum(r[1] for r in rows): fail('a sound gap')
print('SOAK OK')
