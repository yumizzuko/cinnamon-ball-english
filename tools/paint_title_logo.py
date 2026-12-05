# STATUS: one-off helper - English title logo, NOT in the build: the logo is deliberately left in Japanese
"""Translate the game logo: シナモンボール / スイーツパラダイス -> English.

The logo art (palms, wings, the Cinnamoroll wordmark, the ice-cream) is kept;
only the two kana lines are removed and replaced.  The kana are white-outlined
letters on a flat key colour (green 0,255,0 in ti_02, white in st_title), so
each connected blob that does not touch the edge of its box is erased -- the
palms, wings and wordmark that pass through the box touch its edge and stay.

    python tools/paint_title_logo.py  -> build/logo/{ti_02,st_title}.png

Rebuild with the two --set lines in BUILD.txt.
"""
import os
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw, ImageFont

from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'logo')
FONT = os.path.join(ROOT, 'fonts', 'CherryBombOne-Regular.ttf')

GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
BLUE = (36, 123, 181)
PINK = (244, 152, 178)

# box = (x0, y0, x1, y1) exclusive; the big kana line, then the small one
CASES = {
    'menu/ti_02': dict(bg=GREEN, rect=True, big=(25, 85, 234, 131),
                       small=(89, 129, 201, 158)),
    'menu/st_title': dict(bg=WHITE, rect=True, big=(25, 85, 240, 131),
                          small=(96, 129, 199, 158)),
}


def wipe_blobs(img, box, bg, tol=90):
    """Erase every non-background blob in box that does not touch its edge."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    px = img.load()

    def bgish(x, y):
        c = px[x, y]
        return all(abs(c[k] - bg[k]) <= 40 for k in range(3))

    seen = [[False] * w for _ in range(h)]
    erased = 0
    for yy in range(h):
        for xx in range(w):
            if seen[yy][xx] or bgish(x0 + xx, y0 + yy):
                continue
            q = deque([(xx, yy)])
            seen[yy][xx] = True
            cells = []
            touches = False
            while q:
                cx, cy = q.popleft()
                cells.append((cx, cy))
                if cx in (0, w - 1) or cy in (0, h - 1):
                    touches = True
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx]:
                        if not bgish(x0 + nx, y0 + ny):
                            seen[ny][nx] = True
                            q.append((nx, ny))
            if not touches:
                for cx, cy in cells:
                    px[x0 + cx, y0 + cy] = bg
                erased += len(cells)
    return erased


def text_size(text, max_w, max_h, size):
    for cur in range(size, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        box = font.getbbox(text)
        w, h = box[2] - box[0], box[3] - box[1]
        if w <= max_w and h <= max_h:
            return font, w, h
    raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))


def draw(img, text, cx, cy, colour, max_w, max_h, size, outline):
    font, w, h = text_size(text, max_w, max_h, size)
    d = ImageDraw.Draw(img)
    d.text((cx, cy), text, font=font, fill=colour, anchor='mm',
           stroke_width=outline, stroke_fill=outline and (255, 255, 255))


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for path, cfg in CASES.items():
        tex = NTex(bytes(rom.getFileByName(path + '.tex')), name=path)
        img = tex.to_image().convert('RGB')
        if cfg.get('rect'):
            for box in (cfg['big'], cfg['small']):
                ImageDraw.Draw(img).rectangle(box, fill=cfg['bg'])
            e1 = e2 = 0
        else:
            e1 = wipe_blobs(img, cfg['big'], cfg['bg'])
            e2 = wipe_blobs(img, cfg['small'], cfg['bg'])
        draw(img, 'CINNAMON BALL', 130, 108, BLUE, 206, 34, 34, 2)
        draw(img, 'SWEETS PARADISE', (cfg['small'][0] + cfg['small'][2]) // 2,
             143, PINK, cfg['small'][2] - cfg['small'][0] - 6, 20, 16, 2)
        dst = os.path.join(OUT, path.split('/')[-1] + '.png')
        img.save(dst)
        print('%-14s wiped %d + %d px -> %s' % (path, e1, e2, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main())
