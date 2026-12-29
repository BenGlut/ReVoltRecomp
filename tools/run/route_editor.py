#!/usr/bin/env python3
"""route_editor.py: every block the game uploads that is still in video memory on the start pages (boot to the language menu) and in the
track editor, with where it was seen, to add them to the HD pack. logs/shots/ holds the pictures (at the
internal resolution when IR is set). The blocks are recorded only with a pack (GAME_HD)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from revolt import *

seen = {}
def look(where):
    for x in range(0, 1024, 64):
        for y in range(0, 512, 32):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []):
                k = u['hash'], u['w'], u['h']
                if k not in seen: seen[k] = dict(u, where=where); say(where, *k, tuple(u['rect']), tuple(u['src']))
def picture(name):
    call('screenshot_hires' if os.environ.get('IR') else 'screenshot', path=f'{OUT}/{name}.png'); say(name, call('hd_textures'))

drawn = {}                                                    # (page x, page y, bits, clut x, clut y) -> [u0, v0, u1, v1, draws, colours]
def palettes():
    """the textured draws of the last frame: which part of which page is drawn with which palette, and that palette as it is in video memory"""
    r = call('gpu_frame_dump', frame=frame() - 2, count=4000); mode = 0
    if not r.get('ok'): say('gpu_frame_dump', r); return
    for e in r['entries']:
        op, w = int(e['op'], 16), [int(v, 16) if isinstance(v, str) else v for v in e['w']]
        if op == 0xE1: mode = w[0] & 0x1FF; continue
        if 0x20 <= op < 0x40 and op & 4:
            step = 2 + (op >> 4 & 1); corners = 4 if op & 8 else 3
            uv = [w[2 + i * step] for i in range(corners) if 2 + i * step < len(w)]
            if len(uv) < corners: continue
            mode = uv[1] >> 16 & 0x1FF; clut = uv[0] >> 16
            us, vs = [v & 255 for v in uv], [v >> 8 & 255 for v in uv]
        elif 0x60 <= op < 0x80 and op & 4:
            u, v, clut = w[2] & 255, w[2] >> 8 & 255, w[2] >> 16
            size = {0: None, 1: (1, 1), 2: (8, 8), 3: (16, 16)}[op >> 3 & 3] or (w[3] & 0xFFFF, w[3] >> 16)
            us, vs = [u, u + size[0] - 1], [v, v + size[1] - 1]
        else: continue
        bits = (4, 8, 16, 16)[mode >> 7 & 3]
        k = (mode & 15) * 64, (mode >> 4 & 1) * 256, bits, (clut & 63) * 16, clut >> 6 & 511
        d = drawn.get(k)
        if d is None:
            n = {4: 16, 8: 256, 16: 0}[bits]; hex_ = ''
            for at in range(0, n, 128): hex_ += call('vram_peek', x=k[3] + at, y=k[4], w=min(128, n - at), h=1)['hex']
            d = drawn[k] = [255, 255, 0, 0, 0, hex_, []]
        box = min(us), min(vs), max(us), max(vs)
        d[:5] = min(d[0], box[0]), min(d[1], box[1]), max(d[2], box[2]), max(d[3], box[3]), d[4] + 1
        if box not in d[6] and len(d[6]) < 400: d[6].append(box)

for p in (1, 2): put(p)
for i in range(22):
    frames(50); look(f'boot-{i:02d}')
    if i % 3 == 0: picture(f'boot-{i:02d}')
for _ in range(abs(FLAGS[LANG])): press('RIGHT' if FLAGS[LANG] > 0 else 'LEFT', after=60)
press('START')
for i in range(45):                              # the "Loading" strip of the boot program
    frames(20); look(f'loading-{i:02d}')
    if i % 15 == 0: picture(f'loading-{i:02d}')
reach('main-menu', lambda: menu() == MAIN, keys='CROSS', limit=120, patience=200)
for _ in range(5): press('DOWN', after=30)
picture('main'); press('CROSS', after=50); picture('ask')
press('LEFT', after=30); press('CROSS', after=10)        # "Track Editor ?": No is chosen, Yes is on its left
before = call('hd_textures') if os.environ.get('GAME_HD') else None
for i in range(16):
    frames(100); look(f'editor-{i:02d}'); picture(f'editor-{i:02d}'); palettes()
    if i % 2: press('CROSS', after=30); look(f'editor-{i:02d}')
for i, key in enumerate(('START', 'DOWN', 'CROSS', 'TRIANGLE', 'SELECT', 'SQUARE', 'CIRCLE', 'R1', 'L1')):
    press(key, after=60); look(f'menu-{key}'); picture(f'menu-{i}-{key}'); palettes()
if before:                                                # the editor's own draws, loading screen to the last menu
    after = call('hd_textures'); q, m, a = (after[k] - before[k] for k in ('draw_queries', 'matched_draws', 'applied_draws'))
    say(f'hd editor: applied {a} matched {m} of {q} draws')
json.dump([list(k) + d for k, d in sorted(drawn.items())], open(f'{OUT}/cluts.json', 'w'))
json.dump([dict(v) for v in seen.values()], open(f'{OUT}/uploads.json', 'w'), indent=1)
report()
