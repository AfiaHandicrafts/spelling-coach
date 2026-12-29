#!/usr/bin/env python3
"""Draws the app icons with the standard library only.
No argument: writes icons/ for the web app. 'android': writes the launcher and splash art."""
import pathlib, struct, sys, zlib

BG, FG, LINE = (16, 49, 43), (255, 255, 255), (79, 191, 159)

def png(path, size, pixel):
    rows = b''.join(b'\0' + b''.join(bytes(pixel(x, y)) for x in range(size)) for y in range(size))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    pathlib.Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', size, size, 8, 6, 0, 0, 0))
        + chunk(b'IDAT', zlib.compress(rows, 9)) + chunk(b'IEND', b''))

def near(px, py, a, b, r):
    ax, ay, bx, by = *a, *b
    t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
    return (px - ax - t * (bx - ax)) ** 2 + (py - ay - t * (by - ay)) ** 2 <= r * r

def art(size, back=True, scale=1.0, circle=False):
    def pixel(x, y):
        u, v = (x + .5) / size, (y + .5) / size
        if circle and (u - .5) ** 2 + (v - .5) ** 2 > .25:
            return (0, 0, 0, 0)
        u, v = (u - .5) / scale + .5, (v - .5) / scale + .5
        if near(u, v, (.30, .48), (.43, .61), .045) or near(u, v, (.43, .61), (.71, .33), .045):
            return (*FG, 255)
        if near(u, v, (.29, .73), (.71, .73), .022):
            return (*LINE, 255)
        return (*BG, 255) if back else (0, 0, 0, 0)
    return pixel

if sys.argv[1:] == ['android']:
    res = pathlib.Path('android/app/src/main/res')
    for name, k in {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}.items():
        d = res / f'mipmap-{name}'
        png(d / 'ic_launcher.png', int(48 * k), art(int(48 * k)))
        png(d / 'ic_launcher_round.png', int(48 * k), art(int(48 * k), circle=True))
        png(d / 'ic_launcher_foreground.png', int(108 * k), art(int(108 * k), back=False, scale=.8))
    for splash in res.glob('drawable*/splash.png'):
        png(splash, 64, lambda x, y: (*BG, 255))
    (res / 'values/ic_launcher_background.xml').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#10312b</color>\n</resources>\n')
else:
    pathlib.Path('icons').mkdir(exist_ok=True)
    for s in (192, 512):
        png(f'icons/icon-{s}.png', s, art(s))
print('icons written')
