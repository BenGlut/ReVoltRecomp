#!/usr/bin/env python3
"""grain.py <out folder> <disc.cue> [x y side]: one piece of the first track's ground at each step of the HD tool, side by side.
grain.png: the disc | pass 1 | what the AI draws | after keep_colour | the pack's picture without the repair (back to palette entries) | grain given back | the pack's picture with it; the same, lit twice as bright,
below, since the game draws its roads that bright. grain.txt: the grain of each step (the spread of the light around its local mean).
Needs a graphics card. A measure of pictures: nothing runs in the game."""
import multiprocessing, os, struct, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'))
import dualpass as d
import revolt_hdpack as r
from psxfile import Disc


def main():
    out, cue = sys.argv[1], sys.argv[2]
    x, y, side = (int(v) for v in (sys.argv[3:6] or (80, 40, 48)))
    os.makedirs(out, exist_ok=True)
    arts, sheets = r.read(cue, 'LEVELS/NEI1/GFX1', lambda *a: None)
    disc = Disc(r.track1(cue))
    data = next(disc.read(f[1], f[2]) for f in disc.files() if f[0] == 'CD/LEVELS/NEI1/GFX1.BIN')
    a = next(arts[n] for crc, s in sheets.items() if s['data'] == data for n in s['index'][1].values())
    nearest = [b''.join(bytes(d.c16(a.pal[a.px[row // 4 * a.w + col // 4]] or 0x8000)[:3]) + b'\xff' for col in range(a.w * 4)) for row in range(a.h * 4)]
    first = d.plain(a).rows(a.pal)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        say = d.Report(False)
        exe = d.get_ai(os.path.join(out, 'ai'), say)
        src, dst = os.path.join(tmp, 'src'), os.path.join(tmp, 'dst'); os.makedirs(src); os.makedirs(dst)
        d.write_page((os.path.join(src, 'page.png'), [(a, 0, 0)]))
        code, err = d.ask_ai(exe, None, src, dst, say, lambda: None)
        if code or not os.path.exists(os.path.join(dst, 'page.png')): sys.exit('the AI failed: ' + d.last(code, err))
        W, H, c, big = d.read_png(os.path.join(dst, 'page.png'))
    e = d.edge(a); w, h = (a.w + 2 * e) * 2, (a.h + 2 * e) * 2
    cut = b''.join(big[(row * W) * c:(row * W + w * 2) * c] for row in range(h * 2))
    rgb = bytes(v for i in range(0, len(cut), c) for v in cut[i:i + 3])
    raw = [b''.join(rgb[((row + e * 4) * w * 2 + e * 4 + col) * 3:((row + e * 4) * w * 2 + e * 4 + col) * 3 + 3] + b'\xff' for col in range(a.w * 4)) for row in range(a.h * 4)]
    wanted = a.grain or r.GRAIN; a.grain = 0
    second = d.after((a, rgb))
    last = d.Kept(a, d.back(a, second)).rows(a.pal)
    a.grain = wanted
    again = d.after((a, rgb))
    repaired = d.Kept(a, d.back(a, again)).rows(a.pal)

    steps = (('disc', nearest), ('pass 1', first), ('AI', raw), ('AI + colours', second), ('pack', last), ('+ grain', again), ('+ grain, pack', repaired))
    crop = {n: [rows[row][x * 16:(x + side) * 16] for row in range(y * 4, (y + side) * 4)] for n, rows in steps}
    n = side * 4; gap = 8
    W2, H2 = len(steps) * (n + gap), 2 * (n + gap); sheet = bytearray(b'\xff\x00\xff\xff' * (W2 * H2))
    lit = lambda b: bytes(v if i % 4 == 3 else min(255, v * 2) for i, v in enumerate(b))
    report = []
    for k, (name, rows) in enumerate(steps):
        for row in range(n):
            for top, line in ((0, crop[name][row]), (n + gap, lit(crop[name][row]))):
                at = ((top + row) * W2 + k * (n + gap)) * 4; sheet[at:at + n * 4] = line
        light = [[sum(v * m for v, m in zip(crop[name][row][col * 4:col * 4 + 3], (3, 6, 1))) / 10 for col in range(n)] for row in range(n)]
        def spread(step):                                     # around the mean of the step x step dots about it
            total = count = 0
            for row in range(0, n - step + 1, step):
                for col in range(0, n - step + 1, step):
                    cell = [light[i][j] for i in range(row, row + step) for j in range(col, col + step)]; m = sum(cell) / len(cell)
                    total += sum((v - m) ** 2 for v in cell); count += len(cell)
            return (total / count) ** .5
        texel = [[sum(light[i + p][j + q] for p in range(4) for q in range(4)) / 16 for j in range(0, n, 4)] for i in range(0, n, 4)]
        m = [sum(texel[i + p][j + q] for p in range(4) for q in range(4)) / 16 for i in range(0, side - 3, 4) for j in range(0, side - 3, 4)]
        between = [(texel[i][j] - m[(i // 4) * (side // 4) + j // 4]) ** 2 for i in range(side - side % 4) for j in range(side - side % 4)]
        report.append(f'{name:14} grain between texels {(sum(between) / len(between)) ** .5:5.2f}, inside 16 x 16 dots {spread(16):5.2f}')
    d.png(os.path.join(out, 'grain.png'), W2, H2, bytes(sheet))
    open(os.path.join(out, 'grain.txt'), 'w').write(f'NEI1/GFX1, {side} x {side} texels at {x},{y}; flat={a.flat} follow={a.follow}\n' + '\n'.join(report) + '\n')
    print(open(os.path.join(out, 'grain.txt')).read())


if __name__ == '__main__':
    main()
