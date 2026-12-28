#!/usr/bin/env python3.13
"""draw_icon.py: the icon of this port, our own drawing (a radio-controlled car seen from above, its antenna and two radio waves): writes
assets/icon.svg, assets/psxrecomp.png and .ico (the names the framework takes the program's icon from) and docs/logo.svg. Needs Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent; S = 512
BG, ROAD, BODY, GLASS, TYRE, LINE, WAVE = '#14202b', '#22364a', '#ffb02e', '#14202b', '#05080b', '#fff3da', '#46d7c4'
RECT = [  # x0, y0, x1, y1, radius, colour
    (0, 0, S, S, 96, BG), (116, 0, 396, S, 0, ROAD),
    (118, 150, 182, 252, 20, TYRE), (330, 150, 394, 252, 20, TYRE), (106, 318, 182, 440, 22, TYRE), (330, 318, 406, 440, 22, TYRE),
    (160, 122, 352, 430, 64, BODY), (138, 424, 374, 462, 12, BODY), (200, 226, 312, 330, 34, GLASS), (236, 122, 276, 214, 6, LINE),
    (236, 342, 276, 424, 6, LINE)]
ANTENNA = (312, 344, 378, 122); TIP = (378, 122, 17)
ARCS = [(378, 122, 46), (378, 122, 80)]                     # quarter circles up and to the right

def png(size):
    k = 4; im = Image.new('RGBA', (S * k, S * k)); d = ImageDraw.Draw(im)
    def box(x0, y0, x1, y1): return [x0 * k, y0 * k, x1 * k - 1, y1 * k - 1]
    for x0, y0, x1, y1, r, c in RECT:
        if x1 - x0 == 280: d.rectangle(box(x0, y0, x1, y1), fill=c)
        else: d.rounded_rectangle(box(x0, y0, x1, y1), r * k, fill=c)
    for x, y, r in ARCS: d.arc(box(x - r, y - r, x + r, y + r), 285, 15, fill=WAVE, width=16 * k)
    d.line([v * k for v in ANTENNA], fill=LINE, width=10 * k)
    x, y, r = TIP; d.ellipse(box(x - r, y - r, x + r, y + r), fill=WAVE)
    return im.resize((size, size), Image.LANCZOS)

def shapes():
    import math
    out = [f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{r}" fill="{c}"/>' for x0, y0, x1, y1, r, c in RECT]
    for x, y, r in ARCS:
        a, b = math.radians(285), math.radians(15)
        out.append(f'<path d="M{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f} A{r} {r} 0 0 1 {x + r * math.cos(b):.1f} {y + r * math.sin(b):.1f}" '
                   f'fill="none" stroke="{WAVE}" stroke-width="16"/>')
    x0, y0, x1, y1 = ANTENNA; x, y, r = TIP
    return ''.join(out) + f'<path d="M{x0} {y0}L{x1} {y1}" stroke="{LINE}" stroke-width="10"/><circle cx="{x}" cy="{y}" r="{r}" fill="{WAVE}"/>'

(ROOT / 'assets/icon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">{shapes()}</svg>\n')
(ROOT / 'docs/logo.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="128" viewBox="0 0 640 128" role="img" aria-label="Re-Volt Recompiled">'
    f'<rect width="640" height="128" rx="24" fill="{BG}"/><g transform="translate(16 16) scale(0.1875)">{shapes()}</g>'
    '<text x="140" y="78" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif" font-size="40" font-weight="700" fill="#fff3da">Re-Volt Recompiled</text></svg>\n')
png(1024).save(ROOT / 'assets/psxrecomp.png')
png(256).save(ROOT / 'assets/psxrecomp.ico', sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
print('icon drawn')
