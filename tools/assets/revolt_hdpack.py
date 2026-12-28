#!/usr/bin/env python3
"""revolt_hdpack.py - make an HD texture pack for Re-Volt (PS1) from your own disc. Python 3, standard library only.

  revolt_hdpack.py <disc.cue | track 01.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

Keep the pack on your machine: it is made from the game's artwork. This tool contains no game data. The two passes are explained in dualpass.py;
pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + revolt-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the texture that the game uploads.
  T-index.png     red = palette index: one picture follows every palette.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette).

What it reads: the raw pictures of the disc, a .BIN with its .PAL beside it.
  cars (CARS/*/TEXTURE, ZEXTURE)     256 x 128, 256 colours
  tracks and the game's own pages    16 colours, 256 x 256 or 128 x 128, the 512 bytes of the .PAL being sixteen palettes. Which part takes which
                                     palette is written in the models, not beside the picture; for the second pass each 32 x 32 block takes the
                                     palette that gives it the calmest picture, and the result goes back to palette numbers, so that in the game
                                     every part keeps the colours of its own palette."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d
from psxfile import Disc
VERSION = 1      # raise it when the pictures change: the launcher then makes the pack again
BLOCK = 32       # texels: the grain of the palette choice


def track1(source):
    """The data track of the disc, from the .cue or the .bin itself."""
    if not source.lower().endswith('.cue'):
        return source
    for line in open(source, encoding='utf-8', errors='replace'):
        if line.strip().upper().startswith('FILE'):
            return os.path.join(os.path.dirname(os.path.abspath(source)), line.split('"')[1])
    raise ValueError(f'{source}: no track in this .cue')


def calm(px, w, h, palettes):
    """px (16-colour entries) -> entries + 16 x the palette of their block: the one whose neighbours differ least for the colours it shows."""
    rgb = [[((v & 31), (v >> 5) & 31, (v >> 10) & 31) for v in p] for p in palettes]
    out = bytearray(px)
    for by in range(0, h, BLOCK):
        for bx in range(0, w, BLOCK):
            rows = [px[y * w + bx:y * w + min(bx + BLOCK, w)] for y in range(by, min(by + BLOCK, h))]
            used = set().union(*rows)
            pairs = {}
            for r in rows:
                for a, b in zip(r, r[1:]):
                    if a != b: pairs[a, b] = pairs.get((a, b), 0) + 1
            def rough(k):
                c = rgb[k]; shades = len({c[v] for v in used})
                if shades < min(len(used), 3): return float('inf')          # a palette that shows this part as one flat colour is not its own
                return sum(n * (abs(c[a][0] - c[b][0]) + abs(c[a][1] - c[b][1]) + abs(c[a][2] - c[b][2])) for (a, b), n in pairs.items()) / shades
            k = min(range(len(palettes)), key=rough)
            for y in range(by, min(by + BLOCK, h)):
                for x in range(bx, min(bx + BLOCK, w)): out[y * w + x] = k * 16 + px[y * w + x]
    return bytes(out)


def read(source, only, say):
    disc = Disc(track1(source))
    files = {f[0]: (f[1], f[2]) for f in disc.files() if f[3] == 'form1'}
    names = sorted(n for n in files if n.endswith('.BIN') and n[:-4] + '.PAL' in files and (not only or any(o in n for o in only.split(','))))
    if not names:
        raise ValueError('this disc has no Re-Volt picture')
    arts, known, sheets = [], {}, {}
    for name in names:
        data = disc.read(*files[name])
        pal = disc.read(*files[name[:-4] + '.PAL'])
        base = name.rsplit('/', 1)[-1][:-4]
        if len(pal) != 512:
            continue                                                  # not one of the two kinds below; left as on the disc
        colours = struct.unpack('<256H', pal)
        if base in ('TEXTURE', 'ZEXTURE') and '/CARS/' in name and len(data) == 256 * 128:
            w, h, words, mode, px = 256, 128, 128, 1, data
        elif len(data) in (32768, 8192):                              # 16 colours, sixteen palettes
            w = h = 256 if len(data) == 32768 else 128
            words, mode = w // 4, 0
            px = bytes((byte >> shift) & 15 for byte in data for shift in (0, 4))
        else:
            continue
        key = w, h, px, colours
        if key not in known:
            known[key] = len(arts)
            if mode == 1:
                arts.append(d.Art(w, h, px, colours))
            else:
                palettes = [colours[i:i + 16] for i in range(0, 256, 16)]
                arts.append(d.Art(w, h, calm(px, w, h, palettes), colours, follow=16))
        sheet = sheets.setdefault(zlib.crc32(data), dict(w=words, h=h, data=data, put={}))
        place = {(0, 0, w, h): known[key]}
        if mode == 1:
            sheet['put'][1, colours] = place
        else:
            sheet['index'] = (0, place)
    say(0, f'{len(arts)} pictures on the disc')
    return arts, sheets


TOOL = d.Tool('Re-Volt', 'revolt_hdpack.py', VERSION, 'revolt-texture-replacements', read, __doc__,
              only=('--parts', 'only the files whose path holds one of these words, for a test: TOY1,CARS/ADEO'))
if __name__ == '__main__':
    d.run(TOOL)
