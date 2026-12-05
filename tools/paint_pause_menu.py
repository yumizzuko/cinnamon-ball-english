"""Paint the in-game pause menu in English.

pinball/pause/pausemenu.tex is the plate that appears when SELECT is pressed in
a stage: the title banner (ポーズ), two options (つづける / おわる) on the white
plate, and a second, orange copy of the two options on the little card at the
bottom left - that is the selected-line style.  pinball/pause/continuemenu.tex is
the "return to the menu?" prompt (つづける？ / はい / いいえ) in the same two
styles.

Both are 256x256 pictures assembled from a 128-wide tile atlas by a CT01 cell
bank, so the text is repainted on the assembled picture and the builder retiles
it with --set-tiles.  The atlases are nearly full (338 of 352 tiles, and 291 of
304), which is why nothing is grown: the new words are painted inside the boxes
the kana used, in the same colours, and the tile count is checked here.

    python tools/paint_pause_menu.py
    # then, in the build:
    #   --set-tiles pinball/pause/pausemenu.tex=build/pause/pausemenu.png
    #   --set-tiles pinball/pause/continuemenu.tex=build/pause/continuemenu.png
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from ntex_codec import NTex
from ctb_codec import CellBank, assemble

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'pause')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')

WHITE = (255, 255, 255)
BLUE = (99, 156, 198)      # the blue words
ORANGE = (239, 189, 123)   # the orange "selected line" words
YELLOW = (247, 239, 41)    # the banner titles
THRESHOLD = 140

# (box x0,y0,x1,y1), text, colour, outlined title?
# Each item: (box, text, colour, outlined title?, size cap, mode).
#   'rect'    - the box is plain plate, so it is wiped to white first
#   'colours' - the box also holds the plate's ornaments, so only the kana's
#               own colours are erased, never the garland around them
KANA_TITLE = ((247, 239, 41), (99, 156, 198))

MENUS = (
    ('pinball/pause/pausemenu', (
        ((34, 7, 96, 24), 'PAUSE', YELLOW, False, 14, 'rect'),
        ((28, 41, 102, 62), 'CONTINUE', BLUE, False, 15, 'rect'),
        ((33, 65, 92, 86), 'QUIT', BLUE, False, 15, 'rect'),
        ((12, 101, 86, 123), 'CONTINUE', ORANGE, False, 13, 'rect'),
        ((12, 124, 86, 148), 'QUIT', ORANGE, False, 13, 'rect'),
    )),
    ('pinball/pause/continuemenu', (
        ((26, 9, 108, 26), 'CONTINUE?', YELLOW, False, 13, 'rect'),
        ((36, 41, 100, 61), 'YES', BLUE, False, 15, 'rect'),
        ((28, 63, 106, 84), 'NO', BLUE, False, 15, 'rect'),
        ((14, 101, 96, 123), 'YES', ORANGE, False, 13, 'rect'),
        ((10, 124, 96, 148), 'NO', ORANGE, False, 13, 'rect'),
    )),
)


def glyphs(text, sizes, max_w, max_h):
    """The text as a 1-bit mask at the largest size that fits."""
    for size in sizes:
        font = ImageFont.truetype(FONT, size)
        raw = Image.new('L', (256, 48), 0)
        ImageDraw.Draw(raw).text((0, 0), text, font=font, fill=255)
        box = raw.getbbox()
        if not box:
            continue
        m = raw.crop(box).point(lambda v: 255 if v >= THRESHOLD else 0)
        if m.size[0] <= max_w and m.size[1] <= max_h:
            return m, size
    raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))


def grow(mask):
    """The glyph mask dilated by one pixel: a 1 px rim."""
    w, h = mask.size
    out = mask.copy()
    px, src = out.load(), mask.load()
    for y in range(h):
        for x in range(w):
            if src[x, y]:
                continue
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny]:
                        px[x, y] = 255
                        break
                else:
                    continue
                break
    return out


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for tex_path, items in MENUS:
        tex = NTex(bytes(rom.getFileByName(tex_path + '.tex')), name=tex_path)
        bank = CellBank(bytes(rom.getFileByName(tex_path + '.ctb')),
                        tex_path + '.ctb')
        img = assemble(tex, bank).convert('RGB')
        capacity = (tex.w // 8) * (tex.h // 8)
        for box, text, colour, outlined, cap, mode in items:
            x0, y0, x1, y1 = box
            if mode == 'rect':
                ImageDraw.Draw(img).rectangle((x0, y0, x1, y1), fill=WHITE)
            else:
                px = img.load()
                erase = KANA_TITLE if outlined else (colour,)
                wiped = 0
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        if px[x, y] in erase:
                            px[x, y] = WHITE
                            wiped += 1
                print('  %-10s %-10s %d kana px wiped' % ('', text, wiped))
            m, size = glyphs(text, (cap, cap - 1, cap - 2, cap - 3, cap - 4),
                             x1 - x0 + 1, y1 - y0 + 1)
            w, h = m.size
            ox = x0 + (x1 - x0 + 1 - w) // 2
            oy = y0 + (y1 - y0 + 1 - h) // 2
            layers = [(grow(m), BLUE), (m, colour)] if outlined else [(m, colour)]
            for mask, fill in layers:
                stamp = Image.new('L', img.size, 0)
                stamp.paste(mask, (ox, oy))
                img.paste(fill, (0, 0) + img.size, stamp)
            print('  %-10s %-10s size %2d  x %3d..%3d  y %3d..%3d'
                  % (os.path.basename(tex_path), text, size, ox, ox + w - 1,
                     oy, oy + h - 1))
        seen = set()
        for ty in range(img.height // 8):
            for tx in range(img.width // 8):
                seen.add(img.crop((tx * 8, ty * 8, tx * 8 + 8,
                                   ty * 8 + 8)).tobytes())
        dst = os.path.join(OUT, os.path.basename(tex_path) + '.png')
        img.save(dst)
        print('%s: %d tiles of %d -> %s%s'
              % (tex_path, len(seen), capacity, dst,
                 '' if len(seen) <= capacity else '  OVER BUDGET'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
