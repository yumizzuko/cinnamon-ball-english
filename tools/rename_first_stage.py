# STATUS: one-off helper - renamed the first stage to "Ranch"
"""Repaint the first stage name on the hand-edited word sheet as "Ranch".

translated images/04_word_atlas.png (menu/ds_03.tex) carries the same
stage-name list as menu/hb_03.tex in its top-left column.  The first line was
painted "My Dream" for the retail ranch stage; this replaces it with "Ranch"
so the two screens agree.

One-off edit, not part of the build: the PNG is hand art, so this runs once
and leaves every other pixel alone.  It reuses the colours already in that
line (white fill, the blue outline and its antialias ramp) and matches the
line it replaces: Cherry Bomb One, ink top at y 3, left edge at x 16.

    python tools/rename_first_stage.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SRC = os.path.join('translated images', '04_word_atlas.png')
FONT = os.path.join('fonts', 'CherryBombOne-Regular.ttf')
TEXT = 'Ranch'
SIZE = 13
BG = (247, 114, 131)
RECT = (8, 0, 104, 15)      # the whole first line, nothing below it
LEFT = 16
INK_TOP = 3


def main():
    img = Image.open(SRC).convert('RGBA')
    px = img.load()

    def is_ink(c):
        return max(abs(c[i] - BG[i]) for i in range(3)) > 25

    tones = set()
    for y in range(RECT[1], RECT[3] + 1):
        for x in range(RECT[0], RECT[2] + 1):
            c = px[x, y][:3]
            if is_ink(c):
                tones.add(c)
                px[x, y] = BG + (255,)
    print('colours reused from the old line:', sorted(tones))

    font = ImageFont.truetype(FONT, SIZE)
    fill = Image.new('L', (256, 64), 0)
    both = Image.new('L', (256, 64), 0)
    ImageDraw.Draw(fill).text((4, 4), TEXT, font=font, fill=255)
    ImageDraw.Draw(both).text((4, 4), TEXT, font=font, fill=255,
                              stroke_width=1, stroke_fill=255)
    box = both.getbbox()
    fill, both = fill.crop(box), both.crop(box)
    print('%s at %d px: %dx%d' % (TEXT, SIZE, both.width, both.height))

    fp, bp = fill.load(), both.load()
    white = (255, 255, 255)
    outline = (110, 156, 179)
    painted = 0
    for y in range(both.height):
        for x in range(both.width):
            a_all = bp[x, y] / 255.0
            if not a_all:
                continue
            a_fill = fp[x, y] / 255.0
            base = [BG[i] * (1 - a_all) + outline[i] * a_all for i in range(3)]
            col = [base[i] * (1 - a_fill) + white[i] * a_fill for i in range(3)]
            col = tuple(int(round(v)) for v in col)
            # snap onto the tones this line already used
            col = min(tones, key=lambda t: sum((t[i] - col[i]) ** 2
                                               for i in range(3)))
            px[LEFT + x, INK_TOP + y] = col + (255,)
            painted += 1

    xs = [x for y in range(RECT[1], RECT[3] + 1)
          for x in range(RECT[0], RECT[2] + 1) if is_ink(px[x, y][:3])]
    ys = [y for y in range(RECT[1], RECT[3] + 1)
          for x in range(RECT[0], RECT[2] + 1) if is_ink(px[x, y][:3])]
    print('%d px painted; line now x %d..%d, y %d..%d'
          % (painted, min(xs), max(xs), min(ys), max(ys)))

    img.save(SRC)
    return 0


if __name__ == '__main__':
    sys.exit(main())
