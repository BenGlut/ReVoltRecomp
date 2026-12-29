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
  the language menu (LOADER.EXE)     256 x 256, 256 colours, inside the boot program
  tracks and the game's own pages    16 colours, the 512 bytes of the .PAL being sixteen palettes: 256 x 256 or 128 x 128 (MIP), or one row of
                                     tiles of 256 x 64 (EXTRA, CARDFRON). A page is four tiles wide and each tile has the palette of its number;
                                     the second pass sees the page in these colours, and the result goes back to palette numbers, so that the
                                     game may draw a tile with any palette."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dualpass as d
from psxfile import Disc
VERSION = 11      # raise it when the pictures change: the launcher then makes the pack again


GRAIN = 1.0       # how much of the ground's own grain comes back after pass 2


def track1(source):
    """The data track of the disc, from the .cue or the .bin itself."""
    if not source.lower().endswith('.cue'):
        return source
    for line in open(source, encoding='utf-8', errors='replace'):
        if line.strip().upper().startswith('FILE'):
            return os.path.join(os.path.dirname(os.path.abspath(source)), line.split('"')[1])
    raise ValueError(f'{source}: no track in this .cue')


def tiled(px, w, h):
    """16-colour entries -> entries + 16 x the number of their tile. A page is four tiles wide (64 texels on 256, 32 on 128) and the game
    draws each tile with the palette of its number: 0 to 3 along the top, 4 to 7 below, and so on (NOTES.md)."""
    t = w // 4
    return bytes((y // t * 4 + x // t) * 16 + px[y * w + x] for y in range(h) for x in range(w))


def pieces(name, data, pal):
    """The pictures the game sends as 256 colours, or only in part: (words wide, rows, the bytes sent, their 256 or 16 colours[, the halves
    a picture too wide for a page of pass 2 is drawn from]).
    Seen in the running game (NOTES.md): the TV screen, the car boxes, the card pictures, the environment map, the loading screens."""
    base, colours = name.rsplit('/', 1)[-1][:-4], struct.unpack(f'<{len(pal) // 2}H', pal)
    def cut(x, y, wide, rows, stride): return b''.join(data[(y + r) * stride + x:(y + r) * stride + x + wide] for r in range(rows))
    if base == 'ENV': yield 128, 128, data, colours
    elif base == 'TSCREEN':                                                   # sixteen frames of 160 x 128, each with its palette
        for i in range(len(data) // 20480): yield 80, 128, data[i * 20480:(i + 1) * 20480], colours[i * 256:(i + 1) * 256]
    elif base == 'CARBOX':                                                    # the car cards: a sheet 256 wide, four cards of 64 x 52 a row
        for y in range(0, len(data) // 256 - 51, 52):
            for x in range(0, 256, 64): yield 32, 52, cut(x, y, 64, 52, 256), colours
    elif base == 'CARDFRON':                                                  # 16 colours, sent 32 rows at a time: one row of tiles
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
    def drawing(w, h, px, colours, index=False, ground=False):
        """ground: a page of a track's scenery, whose grain pass 2 would wash out (dualpass.regrain). Its number: two places that hold the same texels in the same colours share one drawing. index: 16-colour tiles, one picture for any
        palette. A black 0x8000 in the first entry of a palette is the see-through colour: the game puts 0 there (read in video memory)"""
        if index: colours = tuple(0 if i % 16 == 0 and c == 0x8000 else c for i, c in enumerate(colours))
        key = w, h, px, colours
        if key not in known:
            known[key] = len(arts)
            arts.append(d.Art(w, h, tiled(px, w, h), colours, follow=16) if index else d.Art(w, h, px, colours))
        if ground: arts[known[key]].grain = GRAIN
        return known[key]
    def four_bits(sent): return bytes((byte >> shift) & 15 for byte in sent for shift in (0, 4))
    def letters(px, colours):
        """The menus' font (on INGAME1): cells of 12 x 8 with no line between them. Each letter is a drawing of its own with see-through
        all around, or bits of the letters above and below show along its edges."""
        sides, ends = [[0] * 8] * d.REACH, [[0] * 12] * d.REACH
        cells = [(x, y) for y in range(64, 112, 8) for x in range(64, 244, 12)] + [(x, 112) for x in (64, 76, 88)]
        out = {}
        for x, y in cells:
            at = (y // 64 * 4 + x // 64) * 16
            pal = tuple(0 if i == 0 and c == 0x8000 else c for i, c in enumerate(colours[at:at + 16]))
            arts.append(d.Art(12, 8, b''.join(px[r * 256 + x:r * 256 + x + 12] for r in range(y, y + 8)), pal, (sides, sides, ends, ends), flat=False, follow=1))
            out[x, y, 12, 8] = len(arts) - 1
        return out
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
            w, h = (256, 256) if len(data) == 32768 else (256, 64) if base == 'EXTRA' else (128, 128)
            words, mode = w // 4, 0
            px = four_bits(data)
        else:
            continue
        for colours in (as_sent(name, colours) if mode == 1 else (colours,)):
            ground = mode == 0 and '/LEVELS/' in name and '/FRON/' not in name
            place = {(0, 0, w, h): drawing(w, h, px, colours, mode == 0, ground)}
            sheet = sheets.setdefault(zlib.crc32(data), dict(w=words, h=h, data=data, put={}))
            if mode == 1:
                sheet['put'][1, colours] = place
            else:
                sheet['index'] = (0, place, letters(px, colours)) if name == 'CD/GENERIC/INGAME1.BIN' else (0, place)
    # The page of the race's counters and icons, as the game sends it where a level has rows of its own: INGAME2 with its rows 128 to 191
    # taken from the level's EXTRA.BIN (seen in the menus, with the front end's: NOTES.md).
    hud, extras = 'CD/GENERIC/INGAME2.BIN', [n for n in names if n.endswith('/EXTRA.BIN')]
    if hud in names and extras:
        page, colours = disc.read(*files[hud]), struct.unpack('<256H', disc.read(*files[hud[:-4] + '.PAL']))
        for name in extras:
            rows = struct.unpack('<256H', disc.read(*files[name[:-4] + '.PAL']))[:64]     # the level's own four palettes, for its tiles 8 to 11
            data = page[:128 * 128] + disc.read(*files[name]) + page[192 * 128:]
            if len(data) != len(page): continue
            sheets.setdefault(zlib.crc32(data), dict(w=64, h=256, data=data, put={}))['index'] = (0, {(0, 0, 256, 256): drawing(256, 256, four_bits(data), colours[:128] + rows + colours[192:], True)})
    # When the car screen first shows, the top 256 rows of the card sheet go in one block (its first four rows of cards are whole there);
    # going through the cars then sends one card at a time. Both draw the same pictures.
    box = 'CD/LEVELS/FRON/CARBOX.BIN'
    if box in names:
        sheet, colours = disc.read(*files[box]), struct.unpack_from('<256H', disc.read(*files[box[:-4] + '.PAL']))
        place = {(x, y, 64, 52): drawing(64, 52, b''.join(sheet[r * 256 + x:r * 256 + x + 64] for r in range(y, y + 52)), colours)
                 for y in range(0, 208, 52) for x in range(0, 256, 64)}
        block = sheet[:65536]
        sheets.setdefault(zlib.crc32(block), dict(w=128, h=256, data=block, put={}))['put'][1, colours] = place
    # The boot program's own pictures (read in video memory on the European disc; the American program holds the same bytes, 0x1f8 lower).
    # The language menu: one page of 256 x 256 in 256 colours, its palette behind it. The flags and the line under the English one are
    # drawn apart, so that they do not run into each other.
    boot = files.get('CD/LOADER.EXE')
    if boot and boot[1] == 702464 and (not only or any(o in 'CD/LOADER.EXE' for o in only.split(','))):
        program = disc.read(*boot)
        low = next((n for n in (0, 0x1f8) if zlib.crc32(program[0x6ca0 - n:0x16ca0 - n]) == 0xee636799), None)     # where the menu's page is
    else: low = None
    if low is not None:
        program = bytes(low) + program                                    # the European offsets then serve both
        data, colours = program[0x6ca0:0x16ca0], struct.unpack_from('<256H', program, 0x16ca0)
        place = {(x, y, w, h): drawing(w, h, b''.join(data[r * 256 + x:r * 256 + x + w] for r in range(y, y + h)), colours)
                 for x, y, w, h in ((0, 0, 160, 94), (0, 94, 256, 34), (0, 128, 128, 64), (128, 128, 128, 64), (0, 192, 128, 64), (128, 192, 128, 64))}
        sheets.setdefault(zlib.crc32(data), dict(w=128, h=256, data=data, put={}))['put'][1, colours] = place
        # The start pages of the same program (seen in video memory): the warning as two halves of 256 x 184, each with its palette after
        # it in the bytes that are sent along, and three logo screens of 512 x 256, each sent whole, its palette after it.
        for at in (0x16ea0, 0x228a0):
            sent, colours = program[at:at + 65536], struct.unpack_from('<256H', program, at + 256 * 184)
            sheets.setdefault(zlib.crc32(sent), dict(w=128, h=256, data=sent, put={}))['put'][1, colours] = {(0, 0, 256, 184): drawing(256, 184, sent[:256 * 184], colours)}
        for at in (0x2e2a0, 0x4e4a0, 0x6e6a0):
            sent, colours = program[at:at + 131072], struct.unpack_from('<256H', program, at + 131072)
            place = {}
            for x, beside in ((0, 256), (256, 255)):                          # pass 2 goes on over the joint of the two halves
                n = drawing(256, 256, b''.join(sent[r * 512 + x:r * 512 + x + 256] for r in range(256)), colours)
                lines = [[colours[sent[r * 512 + (beside + k if not x else beside - k)]] for r in range(256)] for k in range(d.REACH)]
                arts[n].around = (lines, None, None, None) if x else (None, lines, None, None)
                place[x, 0, 256, 256] = n
            sheets.setdefault(zlib.crc32(sent), dict(w=256, h=256, data=sent, put={}))['put'][1, colours] = place
        # "Loading" in five languages, 128 x 160: grey letters, sent with a palette the program fades, so one picture follows every palette.
        sent = program[0x8e8a0:0x8e8a0 + 20480]
        arts.append(d.Art(128, 160, sent, struct.unpack_from('<256H', program, 0x938a0), follow=1))
        sheets.setdefault(zlib.crc32(sent), dict(w=64, h=160, data=sent, put={}))['index'] = (1, {(0, 0, 128, 160): len(arts) - 1})
    # The track editor's pages: seven of 16 colours and behind them one picture of 256 x 256 in 256 colours, with the last row of
    # palettes. Page n is drawn with palettes of row n, one over its whole width, not one a tile as in the tracks (read in the game's
    # draws): the first of the row guides both passes, and the picture follows the others.
    pages, rows = files.get('CD/TEDIT/TEXTURES.TPG'), files.get('CD/TEDIT/PALETTES.CLT')
    if pages and rows and pages[1] == 294912 and rows[1] == 4096 and (not only or any(o in 'CD/TEDIT/TEXTURES.TPG' for o in only.split(','))):
        data, colours = disc.read(*pages), struct.unpack('<2048H', disc.read(*rows))
        for n in range(7):
            sent = data[n * 32768:(n + 1) * 32768]
            first = tuple(0 if i == 0 and c == 0x8000 else c for i, c in enumerate(colours[n * 256:n * 256 + 16]))     # see drawing()
            arts.append(d.Art(256, 256, four_bits(sent), first, follow=1))
            sheets.setdefault(zlib.crc32(sent), dict(w=64, h=256, data=sent, put={}))['index'] = (0, {(0, 0, 256, 256): len(arts) - 1})
        sent = data[7 * 32768:]
        place = {(0, 0, 256, 256): drawing(256, 256, sent, colours[7 * 256:])}
        sheets.setdefault(zlib.crc32(sent), dict(w=128, h=256, data=sent, put={}))['put'][1, colours[7 * 256:]] = place
    say(0, f'{len(arts)} pictures on the disc')
    return arts, sheets


TOOL = d.Tool('Re-Volt', 'revolt_hdpack.py', VERSION, 'revolt-texture-replacements', read, __doc__,
              only=('--parts', 'only the files whose path holds one of these words, for a test: TOY1,CARS/ADEO'))
if __name__ == '__main__':
    d.run(TOOL)
