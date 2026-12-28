#!/usr/bin/env python3
"""route_film.py <folder>: 30 seconds of the first race from the green light, every guest picture at 4x (race/f0000.png and up, sound.wav),
stills of the menus and the results, and take.txt. The player's car is handed to the game's own driver (test only).
IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/route_film.py <folder>   (the step and sound capture commands)."""
import math, os, struct, sys, time, wave, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

SIZE, POS, TYPE, CONTROL, NEED = 0x12F0, 0x3D0, 0x8, 0x14, 30 * 50
OUT = os.path.abspath(sys.argv[1]); os.makedirs(f'{OUT}/race', exist_ok=True)
def pos(k): return struct.unpack('<3i', ram(CARS + k * SIZE + POS, 12))
def far(a, b): return int(sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5 / 65536)
def still(name):
    if not call('screenshot_hires', path=f'{OUT}/{name}.png').get('ok'): fail(f'no picture {name}')
    frames(2)

for p in (1, 2): put(p)
frames(1100); still('language'); press('START'); frames(900)
reach('main-menu', lambda: menu() == MAIN, keys='CROSS', limit=120, patience=200); frames(150); still('main')
for screen, value, key in (('select-race', SELECT_RACE, 'CROSS'), ('mode', MODE, 'CROSS'), ('name', NAME, 'CROSS'), ('car', CAR, 'CROSS START'),
                           ('track', TRACK, 'CROSS'), ('summary', SUMMARY, 'CROSS')):
    reach(screen, lambda: menu() == value, keys=key, limit=60, patience=150)
    frames(100); still(screen)
press('CROSS')
end, moving = time.time() + 120, 0
while time.time() < end and moving < 3:   # the green light: the first computer car drives, over the ground, three times in a row
    a = pos(1); frames(10); b = pos(1)
    moving = moving + 1 if menu() == 0 and 1 < far((a[0], a[2]), (b[0], b[2])) < 2000 else 0   # one jump alone: the track being loaded
if moving < 3: fail('the race never started')
call('write_ram', addr=hex(CARS + CONTROL), val='0x2'); call('write_ram', addr=hex(CARS + TYPE), val='0x3')

def tap():
    r = call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1)
    if not r.get('ok'): fail(f'no sound capture in this build: {r}')
    return r['tap_total']

r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
first = tap(); where = pos(0); gone = 0
for at in range(NEED):
    if not call('step', frames=1, wait=True).get('ok'): fail('no step')
    r = call('screenshot_hires', path=f'{OUT}/race/f{at:04d}.png')
    if not r.get('ok'): fail(f'no picture {at}: {r}')
    if at % 250 == 249:
        d = far(where, pos(0)); where = pos(0); gone += d; say('picture', at + 1, 'car moved', d)
last = tap()
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(first), count=str(last - first))
if not r.get('ok'): fail(f'no sound: {r}')
call('continue'); os.remove(f'{OUT}/one.wav')
w_ = wave.open(f'{OUT}/sound.wav'); pcm = w_.readframes(w_.getnframes())
holes = sum(1 for i in range(0, len(pcm) - 1764, 1764) if not any(pcm[i:i + 1764]))     # hundredths of a second of pure silence
where, n = pos(0), 0
while n < 80:                                                # to the finish line, for the picture of the results
    frames(500); n += 1; p = pos(0); d = far(where, p); where = p
    if n > 3 and d < 10: break
frames(300); still('results')
miss = call('dispatch_stats').get('miss_total')
w, h = struct.unpack('>II', open(f'{OUT}/race/f0000.png', 'rb').read()[16:24])
open(f'{OUT}/take.txt', 'w').write(f'''Re-Volt (Europe) on macOS, English
pictures: {NEED} (race/), one per VBlank, 50 a second, taken at {w}x{h}, internal resolution 4x
a single race on Toys in the Hood 1, four cars, from the green light; the player's car was driven by the game's own driver (written in memory)
sound: 44100 Hz stereo, {(last - first) / 44100:.2f} s, of the same play; {holes} hundredths of a second are pure silence
unknown dispatches: {miss}
''')
print(open(f'{OUT}/take.txt').read())
def squeeze(path):                              # the engine writes its pictures uncompressed: the same PNG, deflated
    d = open(path, 'rb').read(); at, head, data = 8, b'', b''
    while at < len(d):
        n = struct.unpack('>I', d[at:at + 4])[0]; kind = d[at + 4:at + 8]
        if kind == b'IDAT': data += d[at + 8:at + 8 + n]
        elif kind != b'IEND': head += d[at:at + 12 + n]
        at += 12 + n
    chunk = lambda kind, body: struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    open(path, 'wb').write(d[:8] + head + chunk(b'IDAT', zlib.compress(zlib.decompress(data), 6)) + chunk(b'IEND', b''))
for folder in (OUT, f'{OUT}/race'):
    for f in sorted(os.listdir(folder)):
        if f.endswith('.png'): squeeze(f'{folder}/{f}')
report()
if not 29.8 < (last - first) / 44100 < 30.4 or holes > 20: fail('the sound is not the 30 seconds of this play')
if gone < 100: fail('the car did not drive')
print('FILM OK')
