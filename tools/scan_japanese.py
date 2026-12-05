# STATUS: audit tool, not a build step - sweep for Japanese art
"""Scan the retail ROM for textures that still carry Japanese art.

Read-only: nothing is written to the ROM and no texture is changed.  For every
.tex in the ROM it

  * assembles the picture (from the .ctb cell bank when there is one, otherwise
    straight from the texture),
  * measures the atlas: pixel size, tile capacity, tiles the retail picture
    actually uses, and the spare tiles that leaves,
  * looks for text-like rows of glyphs, so the report can point at what is left
    in Japanese instead of listing all 542 textures.

The detector is deliberately blunt - it does not know kana from icons.  It
takes the texture's most common colour as the background, treats everything
else as ink, cuts the ink into connected blobs, and keeps rows of four or more
blobs that are about the same height, evenly spaced and small (the shape a line
of kana makes).  Rows it finds are reported with their pixel box so they can be
eyeballed afterwards.

    python tools/scan_japanese.py            # prints a table
    python tools/scan_japanese.py --json out.json
"""
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom

from ntex_codec import NTex
from ctb_codec import CellBank, assemble

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')


def picture(rom, ids, path):
    """The texture's picture, the way the game sees it."""
    t = NTex(bytes(rom.files[ids[path + '.tex']]), name=path)
    if path + '.ctb' in ids:
        b = CellBank(bytes(rom.files[ids[path + '.ctb']]), name=path)
        img = assemble(t, b)
    else:
        img = t.to_image()
    return t, img.convert('RGB')


def tiles_used(img):
    seen = set()
    for ty in range(img.height // 8):
        for tx in range(img.width // 8):
            seen.add(img.crop((tx * 8, ty * 8, tx * 8 + 8,
                               ty * 8 + 8)).tobytes())
    return len(seen)


def blobs(ink, w, h):
    """Connected components of the ink mask, as (x0, y0, x1, y1, n)."""
    seen = bytearray(w * h)
    out = []
    for sy in range(h):
        for sx in range(w):
            i = sy * w + sx
            if seen[i] or not ink[i]:
                continue
            stack = [i]
            seen[i] = 1
            xs, ys = [], []
            while stack:
                j = stack.pop()
                y, x = divmod(j, w)
                xs.append(x)
                ys.append(y)
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            k = ny * w + nx
                            if not seen[k] and ink[k]:
                                seen[k] = 1
                                stack.append(k)
            if len(xs) >= 6:
                out.append((min(xs), min(ys), max(xs), max(ys), len(xs)))
    return out


def text_rows(img):
    """Rows of evenly spaced, similar-sized blobs - the shape of a text line."""
    w, h = img.size
    px = img.load()
    colour = Counter(img.getdata()).most_common(1)[0][0]
    ink = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            ink[y * w + x] = 0 if px[x, y] == colour else 1
    bs = blobs(ink, w, h)
    rows = []
    for b in sorted(bs, key=lambda b: (b[1], b[0])):
        gw, gh = b[2] - b[0] + 1, b[3] - b[1] + 1
        if gw > 32 or gh > 32 or gh < 4:
            continue
        placed = False
        for r in rows:
            if b[1] <= r['y1'] and b[3] >= r['y0'] and \
                    abs(gh - r['h']) <= max(2, r['h'] // 2):
                r['x0'] = min(r['x0'], b[0])
                r['x1'] = max(r['x1'], b[2])
                r['y0'] = min(r['y0'], b[1])
                r['y1'] = max(r['y1'], b[3])
                r['n'] += 1
                r['w'].append(gw)
                placed = True
                break
        if not placed:
            rows.append({'x0': b[0], 'x1': b[2], 'y0': b[1], 'y1': b[3],
                         'n': 1, 'h': gh, 'w': [gw]})
    out = []
    for r in rows:
        if r['n'] < 4:
            continue
        width = r['x1'] - r['x0'] + 1
        if width < 10:
            continue
        out.append({'x0': r['x0'], 'x1': r['x1'], 'y0': r['y0'],
                    'y1': r['y1'], 'glyphs': r['n']})
    return out


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    ids = {rom.filenames.filenameOf(i): i for i in range(len(rom.files))}
    paths = [p[:-4] for p in ids if p.endswith('.tex')]
    report = []
    for path in sorted(paths):
        try:
            t, img = picture(rom, ids, path)
        except Exception as exc:              # unreadable texture: skip it
            print('skip %-40s %s' % (path, exc))
            continue
        cap = (t.w // 8) * (t.h // 8)
        used = tiles_used(img)
        rows = text_rows(img)
        report.append({'path': path, 'w': t.w, 'h': t.h,
                       'bpp': t.bpp, 'ctb': path + '.ctb' in ids,
                       'capacity': cap, 'used': used, 'spare': cap - used,
                       'rows': rows})
    hits = [r for r in report if r['rows']]
    print('%d textures, %d with text-like rows\n' % (len(report), len(hits)))
    for r in hits:
        print('%-38s %3dx%-3d %s cap %3d used %3d spare %3d  rows %s'
              % (r['path'], r['w'], r['h'], 'ctb' if r['ctb'] else '   ',
                 r['capacity'], r['used'], r['spare'],
                 ' '.join('(%d,%d)-(%d,%d)/%d' % (x['x0'], x['y0'], x['x1'],
                                                  x['y1'], x['glyphs'])
                          for x in r['rows'])))
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump(report, fh)
        print('\nwrote %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
