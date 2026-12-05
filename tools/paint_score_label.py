"""Paint the "スコア" label of the in-game score sheet in English.

pinball/score/score.tex is the 128x32 sheet the game blits over the play field:
a medal and a Cinnamoroll head, then the word スコア, then another head on the
top row, and "0123456789 x" plus "1UP" underneath.  The word is orange
#F7BD7B with a blue #4A84FF ring inside a white outline - the same chunky
lettering the rest of the HUD uses.

Only the word is repainted.  It sits in its own gap between the two heads
(x 63..94, y 1..15), so the wipe and the new letters stay inside that gap and
every other pixel of the sheet is retail art.  This texture is a plain 128x32
picture with no cell bank, so it goes through --set and cannot grow.

    python tools/paint_score_label.py
    # then, in the build:
    #   --set pinball/score/score.tex=build/hud/score.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image

import ndspy.rom

from ntex_codec import NTex
import lettering as L

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
BASE = 'pinball/score/score'
OUT = os.path.join('build', 'hud', 'score.png')

BOX = (63, 0, 94, 15)          # the kana's own 32x16 slot, inclusive
TEXT = 'SCORE'
FACE = 'ComicNeue-Bold.ttf'
RIM = L.WHITE                  # palette: the white outline
BODY = (74, 132, 255)          # palette: the blue ring
CORE = (247, 189, 123)         # palette: the orange body


def glyph_mask(text, size):
    """The word as a 1-bit mask, drawn at its final size (no antialias)."""
    from PIL import ImageFont, ImageDraw, Image
    font = ImageFont.truetype(
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     'fonts', FACE), size)
    w = int(font.getlength(text) + 0.999) + 4
    img = Image.new('L', (w, size * 2), 0)
    ImageDraw.Draw(img).text((2, 0), text, font=font, fill=255)
    img = img.point(lambda v: 255 if v >= 110 else 0)
    return img.crop(img.getbbox())


def grow(mask, n):
    """The mask grown by n pixels on all sides: an outline ring."""
    img = mask
    for _ in range(n):
        w, h = img.size
        out = Image.new('L', (w + 2, h + 2), 0)
        out.paste(img, (1, 1))
        src, dst = out.load(), out.load()
        grown = out.copy()
        dst = grown.load()
        for y in range(h + 2):
            for x in range(w + 2):
                if src[x, y]:
                    continue
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w + 2 and 0 <= ny < h + 2 and src[nx, ny]:
                            dst[x, y] = 255
                            break
                    else:
                        continue
                    break
        img = grown
    return img


def pick_mask():
    """The word with a 1 px white ring, at the largest size that fits."""
    x0, y0, x1, y1 = BOX
    max_w, max_h = x1 - x0 + 1, y1 - y0 + 1
    best = None
    for size in range(6, 16):
        m = glyph_mask(TEXT, size)
        ring = grow(m, 1)
        if ring.size[0] <= max_w and ring.size[1] <= max_h:
            best = m
        else:
            break
    if best is None:
        raise SystemExit('SCORE does not fit %dx%d' % (max_w, max_h))
    return best, max_w, max_h


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(rom.getFileByName(BASE + '.tex'), name=BASE + '.tex')
    img = tex.to_image().convert('RGB')
    mask, max_w, max_h = pick_mask()
    L.wipe(img, BOX, L.PINK)
    x0, y0, x1, y1 = BOX
    ring = grow(mask, 1)
    ox = x0 + (max_w - ring.width) // 2
    oy = y0 + (max_h - ring.height) // 2
    # The kana had a white outline and a blue ring inside it.  This slot is
    # exactly the kana's box (32x16) - anything wider is clipped by the game -
    # so the blue ring goes and the word keeps the white outline and the orange
    # body: the only two layers that still read at this size, and the white
    # ring is what keeps the word visible against the green play field.
    st = Image.new('L', img.size, 0)
    st.paste(ring, (ox, oy))
    img.paste(RIM, (0, 0) + img.size, st)
    st = Image.new('L', img.size, 0)
    st.paste(mask, (ox + 1, oy + 1))
    img.paste(CORE, (0, 0) + img.size, st)
    sprite = ring
    ox, oy = ox + 1, oy + 1
    if not os.path.isdir(os.path.dirname(OUT)):
        os.makedirs(os.path.dirname(OUT))
    img.save(OUT)
    print('score.tex: "%s" ink %dx%d, slot %dx%d, x %d y %d -> %s'
          % (TEXT, sprite.width, sprite.height, max_w, max_h, ox, oy, OUT))
    return 0


if __name__ == '__main__':
    sys.exit(main())
