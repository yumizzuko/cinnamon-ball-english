"""Translate the word at the end of the minigame score strip.

pinball/score/minigamescore.tex (128x32) is the little panel the minigames
print along the top of the play field: a row of goal icons, then the word
クリア (CLEAR) in the same white-on-blue the score number uses, and a row of
digits below.  The word is the only Japanese on the sheet.

It is repainted white with a 1 px #4A84FF keyline - the sheet's own two
colours for lettering - inside the space the kana used, and the icons, the
digits and the transparent matte are left exactly as they are.

    python tools/paint_minigame_clear.py     # writes build/words/minigamescore.png

Rebuild with its --set line in BUILD.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw, ImageFont

from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
SOURCE = 'pinball/score/minigamescore.tex'
OUT = os.path.join(ROOT, 'build', 'words', 'minigamescore.png')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')

TEXT = 'CLEAR'
MATTE = (247, 115, 132)      # palette index 0, not drawn
WHITE = (255, 255, 255)
INK = (74, 132, 255)         # the blue the digits are outlined in
BOX = (80, 0, 127, 16)       # the kana, to the right edge of the sheet
MAX_W, MAX_H = 46, 12        # the kana were 35 px wide, 15 px tall
CENTRE = 104                 # middle of the word's own span


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(bytes(rom.getFileByName(SOURCE)), name=SOURCE)
    img = tex.to_image().convert('RGB')
    if img.size != (128, 32):
        raise SystemExit('%s decoded to %dx%d, expected 128x32'
                         % (SOURCE, img.width, img.height))

    x0, y0, x1, y1 = BOX
    px = img.load()
    wiped = 0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[x, y] != MATTE:
                px[x, y] = MATTE
                wiped += 1

    mask = size = None
    for cur in range(15, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        raw = Image.new('L', (64, 40), 0)
        ImageDraw.Draw(raw).text((0, 0), TEXT, font=font, fill=255)
        m = raw.crop(raw.getbbox()).point(lambda v: 255 if v >= 140 else 0)
        if m.size[0] <= MAX_W and m.size[1] <= MAX_H:
            mask, size = m, cur
            break
    if mask is None:
        raise SystemExit('%r does not fit the kana box' % TEXT)

    w, h = mask.size
    ox = CENTRE - w // 2
    oy = (y1 + 1) // 2 - h // 2

    rim = mask.copy()
    rp, sp = rim.load(), mask.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y]:
                continue
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and sp[nx, ny]:
                        rp[x, y] = 255
                        break

    # a 1 px rim closes the counters of letters this size, so the word is
    # drawn in the sheet's white only: on the transparent matte that is how
    # the digits' faces read too
    for m, fill in ((mask, WHITE),):
        st = Image.new('L', img.size, 0)
        st.paste(m, (ox, oy))
        img.paste(fill, (0, 0) + img.size, st)

    out_dir = os.path.dirname(OUT)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    img.save(OUT)
    print('%s: %d retail px wiped, %r at %d px, %dx%d at %d,%d'
          % (os.path.basename(OUT), wiped, TEXT, size, w, h, ox, oy))
    return 0


if __name__ == '__main__':
    sys.exit(main())
