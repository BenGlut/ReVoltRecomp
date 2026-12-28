#!/usr/bin/env python3
"""addresses.py <folder of GAMEx.EXE>: where each address that the routes read in the English program lives in the French, German, Italian and
Spanish programs (C44). No run of the game: each reference to the English address (a lui pair in the code, or a pointer in the data) is looked for
in the other program with addresses masked out, and the address found there is read back. Prints one Python dict per language."""
import re, struct, sys, os
from collections import Counter

ENGLISH = dict(MENU=0x800A32B0, MAIN=0x8009BC90, SELECT_RACE=0x8009BE90, MODE=0x8009BDBC, NAME=0x8009C014, CAR=0x8009C064, TRACK=0x8009C104,
               SUMMARY=0x8009C228, OPTIONS=0x8009C278, GAMESET=0x8009C34C, LOADSAVE=0x800A4214, CONFIRM=0x8009CB8C, CARS=0x800B86B0)
BASE = 0x80010000

def words(path):
    d = open(path, 'rb').read()[0x800:]
    return list(struct.unpack(f'<{len(d) // 4}I', d[:len(d) // 4 * 4]))

def pointer(w): return 0x80010000 <= w < 0x80200000

def shape(w):
    """An instruction or data word without the parts that move from one program to another."""
    if pointer(w): return 'p'
    op = w >> 26
    if op in (2, 3): return op << 26                                    # j, jal: the target
    if op == 15: return w & 0xFFFF0000                                  # lui
    rs = (w >> 21) & 31
    if op in (8, 9, 13, 32, 33, 35, 36, 37, 40, 41, 43) and rs not in (0, 29): return w & 0xFFFF0000   # low half of an address
    return w

def references(code, addr):
    """(index of the word that holds the address or its low half, how to read it there)."""
    out, hi = [], (addr + 0x8000) >> 16
    for i, w in enumerate(code):
        if w == addr: out.append((i, None))
        if w >> 26 == 15 and w & 0xFFFF == hi:                          # lui: the low half within the next instructions
            reg = (w >> 16) & 31
            for j in range(i + 1, min(i + 12, len(code))):
                v = code[j]
                if (v >> 26) in (9, 32, 33, 35, 36, 37, 40, 41, 43) and (v >> 21) & 31 == reg and (hi << 16) + ((v & 0xFFFF ^ 0x8000) - 0x8000) == addr:
                    out.append((j, i)); break
    return out

def find(en, other_shapes, index, ref, span):
    j, i = ref
    a, b = j - span, j + span + 1
    if i is not None: a = min(a, i)
    want = [shape(w) for w in en[a:b]]
    hits = [k for k in index.get(want[j - a], ()) if k - (j - a) >= 0 and other_shapes[k - (j - a):k - (j - a) + len(want)] == want]
    return hits, j, i

def main(folder):
    en = words(os.path.join(folder, 'GAMEE.EXE'))
    for lang in 'FGIS':
        ot = words(os.path.join(folder, f'GAME{lang}.EXE'))
        shapes = [shape(w) for w in ot]
        index = {}
        for k, s in enumerate(shapes): index.setdefault(s, []).append(k)
        got, notes = {}, []
        for name, addr in ENGLISH.items():
            votes = Counter()
            for ref in references(en, addr)[:40]:
                for span in (16, 10, 6, 4):
                    hits, j, i = find(en, shapes, index, ref, span)
                    if len(hits) != 1: continue
                    k = hits[0]
                    if i is None: v = ot[k]
                    else:
                        lui = ot[k - (j - i)]
                        v = ((lui & 0xFFFF) << 16) + ((ot[k] & 0xFFFF ^ 0x8000) - 0x8000)
                    if pointer(v): votes[v] += 1
                    break
            if votes:
                got[name] = votes.most_common(1)[0][0]
                if len(votes) > 1: notes.append(f'{name}: {", ".join(f"{v:#x} x{n}" for v, n in votes.most_common())}')
                else: notes.append(f'{name}: {sum(votes.values())}')
            else: notes.append(f'{name}: NOT FOUND ({len(references(en, addr))} references)')
        print(f"'{lang}': dict(" + ', '.join(f'{k}={v:#010x}' for k, v in got.items()) + '),')
        print('#  ' + '; '.join(notes))

main(sys.argv[1])
