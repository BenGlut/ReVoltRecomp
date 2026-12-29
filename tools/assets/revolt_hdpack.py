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
import collections, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d
from psxfile import Disc
VERSION = 5      # raise it when the pictures change: the launcher then makes the pack again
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
            pairs, count = {}, collections.Counter()
            for r in rows:
                count.update(r)
                for a, b in zip(r, r[1:]):
                    if a != b: pairs[a, b] = pairs.get((a, b), 0) + 1
            def rough(k):
                c = rgb[k]; shades = len({c[v] for v in used})
                if shades < min(len(used), 3): return float('inf')          # a palette that shows this part as one flat colour is not its own
                def apart(a, b): return abs(c[a][0] - c[b][0]) + abs(c[a][1] - c[b][1]) + abs(c[a][2] - c[b][2])
                # Neighbours against any two texels of the block, so that a dark palette does not win because all its colours are close;
                # the power above 1 prefers, of two palettes of the same shape, the one that shows it more (white letters, not dark green).
                spread = sum(n * m * apart(a, b) for a, n in count.items() for b, m in count.items()) / sum(count.values()) ** 2
                return sum(n * apart(a, b) for (a, b), n in pairs.items()) / spread ** 1.25 if spread else float('inf')
            k = min(range(len(palettes)), key=rough)
            for y in range(by, min(by + BLOCK, h)):
                for x in range(bx, min(bx + BLOCK, w)): out[y * w + x] = k * 16 + px[y * w + x]
    return bytes(out)


def pieces(name, data, pal):
    """The pictures the game sends as 256 colours, or only in part: (words wide, rows, the bytes sent, their 256 or 16 colours[, the halves
    a picture too wide for a page of pass 2 is drawn from]).
    Seen in the running game (NOTES.md): the TV screen, the car boxes, the card pictures, the environment map, the loading screens."""
    base, colours = name.rsplit('/', 1)[-1][:-4], struct.unpack(f'<{len(pal) // 2}H', pal)
    def cut(x, y, wide, rows, stride): return b''.join(data[(y + r) * stride + x:(y + r) * stride + x + wide] for r in range(rows))
    if base == 'ENV': yield 128, 128, data, colours
    elif base == 'TSCREEN':                                                   # sixteen frames of 160 x 128, each with its palette
        for i in range(len(data) // 20480): yield 80, 128, data[i * 20480:(i + 1) * 20480], colours[i * 256:(i + 1) * 256]
    elif base == 'CARBOX':                                                    # a sheet 256 wide: boxes of 64 x 128
        rows = len(data) // 256
        for y in sorted({*range(0, rows - 127, 128), rows - 128}):
            for x in range(0, 256, 64): yield 32, 128, cut(x, y, 64, 128, 256), colours
    elif base == 'CARDFRON':                                                  # 16 colours, sent 32 rows at a time
        for y in range(0, len(data) // 128, 32): yield 64, 32, data[y * 128:(y + 32) * 128], colours
    elif base in ('LOADGAME', 'TITLE'): yield 128, 256, data, colours
    elif base in ('AKLM', 'AKLMLON', 'LEGAL'):                                # 512 x 256: whole, and as its two halves
        halves = [cut(x, 0, 256, 256, 512) for x in (0, 256)]
        for half in halves: yield 128, 256, half, colours
        yield 256, 256, data, colours, halves


def as_sent(name, colours):
    """The palette as the disc holds it, and as the game sends it where it changes it first (compared in video memory, NOTES.md): a car's
    opaque black goes see-through, the first colour of the environment map goes opaque, the first one of a TV frame becomes the darkest red."""
    yield colours
    if '/CARS/' in name: changed = tuple(0 if c == 0x8000 else c for c in colours)
    elif name.endswith('/ENV.BIN') and colours[0] == 0: changed = (0x8000,) + colours[1:]
    elif name.endswith('/TSCREEN.BIN') and colours[0] == 0x8000: changed = (1,) + colours[1:]
    else: return
    if changed != colours: yield changed


def read(source, only, say):
    disc = Disc(track1(source))
    files = {f[0]: (f[1], f[2]) for f in disc.files() if f[3] == 'form1'}
    names = sorted(n for n in files if n.endswith('.BIN') and n[:-4] + '.PAL' in files and (not only or any(o in n for o in only.split(','))))
    if not names:
        raise ValueError('this disc has no Re-Volt picture')
    arts, known, sheets = [], {}, {}
    def drawing(w, h, px, colours, index=False):
        """its number: two places that hold the same texels in the same colours share one drawing"""
        key = w, h, px, colours
        if key not in known:
            known[key] = len(arts)
            palettes = [colours[i:i + 16] for i in range(0, 256, 16)]
            arts.append(d.Art(w, h, calm(px, w, h, palettes), colours, follow=16) if index else d.Art(w, h, px, colours))
        return known[key]
    def four_bits(sent): return bytes((byte >> shift) & 15 for byte in sent for shift in (0, 4))
    for name in names:
        data = disc.read(*files[name])
        pal = disc.read(*files[name[:-4] + '.PAL'])
        base = name.rsplit('/', 1)[-1][:-4]
        for words, h, sent, first, *halves in pieces(name, data, pal):
            for colours in as_sent(name, first):
                index = base == 'CARDFRON'                        # 16 colours, several palettes: one picture follows them
                parts = halves[0] if halves else (sent,)
                w = words * (4 if index else 2) // len(parts)
                place = {(k * w, 0, w, h): drawing(w, h, four_bits(part) if index else part, colours, index) for k, part in enumerate(parts)}
                sheet = sheets.setdefault(zlib.crc32(sent), dict(w=words, h=h, data=sent, put={}))
                if index: sheet['index'] = (0, place)
                else: sheet['put'][1, colours] = place
        if base in ('CARDFRON', 'ENV'):                          # sent one way only: the same bytes cannot stand for two shapes
            continue
        if len(pal) != 512:
            continue                                                  # not one of the two kinds below; left as on the disc
        colours = struct.unpack('<256H', pal)
        if base in ('TEXTURE', 'ZEXTURE') and '/CARS/' in name and len(data) == 256 * 128:
            w, h, words, mode, px = 256, 128, 128, 1, data
        elif len(data) in (32768, 8192):                              # 16 colours, sixteen palettes
            w = h = 256 if len(data) == 32768 else 128
            words, mode = w // 4, 0
            px = four_bits(data)
        else:
            continue
        for colours in (as_sent(name, colours) if mode == 1 else (colours,)):
            place = {(0, 0, w, h): drawing(w, h, px, colours, mode == 0)}
            sheet = sheets.setdefault(zlib.crc32(data), dict(w=words, h=h, data=data, put={}))
            if mode == 1:
                sheet['put'][1, colours] = place
            else:
                sheet['index'] = (0, place)
    # The page of the race's counters and icons, as the game sends it where a level has rows of its own: INGAME2 with its rows 128 to 191
    # taken from the level's EXTRA.BIN (seen in the menus, with the front end's: NOTES.md).
    hud, extras = 'CD/GENERIC/INGAME2.BIN', [n for n in names if n.endswith('/EXTRA.BIN')]
    if hud in names and extras:
        page, colours = disc.read(*files[hud]), struct.unpack('<256H', disc.read(*files[hud[:-4] + '.PAL']))
        for name in extras:
            data = page[:128 * 128] + disc.read(*files[name]) + page[192 * 128:]
            if len(data) != len(page): continue
            sheets.setdefault(zlib.crc32(data), dict(w=64, h=256, data=data, put={}))['index'] = (0, {(0, 0, 256, 256): drawing(256, 256, four_bits(data), colours, True)})
    say(0, f'{len(arts)} pictures on the disc')
    return arts, sheets


TOOL = d.Tool('Re-Volt', 'revolt_hdpack.py', VERSION, 'revolt-texture-replacements', read, __doc__,
              only=('--parts', 'only the files whose path holds one of these words, for a test: TOY1,CARS/ADEO'))
if __name__ == '__main__':
    d.run(TOOL)
