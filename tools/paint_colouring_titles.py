"""Paint the colouring-picture titles (menu/nm_03.tex) in English.

menu/nm_03.tex is the list of the twelve colouring pictures: two columns of
16-px rows, six on the left and five on the right, the last one still ??????.
The engine draws this picture as it is, so every line just has to stay inside
its own row and column.

Lettering follows the rest of the repaints: Cherry Bomb One, white fill, a 1 px
outline in the texture's own ink #639CC6, each line centred in its row.  The
retail kana are centred on x 47.5 (left) and x 175.5 (right), and the title
plate the card screen draws over these strips is positioned around that, not
around the middle of the 128-px half: shifting the words to x 63.5/191.5 pushed
every title about 16 px right of the plate.  They are centred where the retail
kana sat, so a line may only be 95 px wide and the two long ones are shortened
to fit.

    python tools/paint_colouring_titles.py                 # writes the picture
    python tools/paint_colouring_titles.py --size 10 --out ...

The script wipes every non-background pixel out of each row before it draws, so
it is idempotent and always starts from the retail kana, whatever state the PNG
is in.  Rebuild with the --set line in BUILD.txt.
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from ntex_codec import NTex

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
SOURCE = 'menu/nm_03.tex'
OUT = os.path.join('translated images', 'colouring_titles.png')
FONT = os.path.join('fonts', 'CherryBombOne-Regular.ttf')
FONT_SIZE = 9

PAGE_PINK = (247, 115, 132)   # palette 0, the page behind the words
WHITE = (255, 255, 255)
INK = (99, 156, 198)          # the blue of the retail outline

ROW_H = 16
TOP = 96                      # first row of titles
ROWS = 6
COL_SPLIT = 128               # left column may use x 0..127, right x 128..255
LEFT_CENTRE = 47.5          # where the retail kana sat
RIGHT_CENTRE = 175.5
MAX_W = 95                    # widest a line may be, around its centre

# (column, row, text, Japanese on the retail sheet)
LINES = [
    ('L', 0, 'CINNAMOROLL ART',       '\u30b7\u30ca\u30e2\u30f3\u3068\u30ab\u30e9\u30d5\u30eb'),
    ('L', 1, 'FRUIT BOY',             '\u30d5\u30eb\u30fc\u30c4\u30dc\u30fc\u30a4'),
    ('L', 2, 'DREAM WALK',            '\u3086\u3081\u306e\u304a\u3055\u3093\u307d'),
    ('L', 3, 'SWEET MAKING',          '\u304a\u304b\u3057\u3065\u304f\u308a'),
    ('L', 4, 'AUTUMN TREATS',         '\u3042\u304d\u306e\u307f\u304b\u304f'),
    ('L', 5, 'ON A BROOM',            '\u307b\u3046\u304d\u306b\u306e\u3063\u3066'),
    ('R', 0, 'NAP TIME',              '\u304a\u3072\u308b\u306d'),
    ('R', 1, 'PRESENT',               '\u30d7\u30ec\u30bc\u30f3\u30c8'),
    ('R', 2, 'GOOD FRIENDS',          '\u306a\u304b\u3088\u3057'),
    ('R', 3, 'LITTLE FUTON',           '\u304a\u3061\u3073\u306e\u3075\u3068\u3093'),
    ('R', 4, '??????',                '??????'),
]


def cell_rect(col, row):
    """The area a row may paint in: its 16-px strip, inside its column."""
    x0, x1 = (0, COL_SPLIT - 1) if col == 'L' else (COL_SPLIT, 255)
    y0 = TOP + row * ROW_H
    return x0, y0, x1, y0 + ROW_H - 1


def wipe(img, rect):
    """Clear a cell back to the page, so re-runs start from a clean row."""
    px = img.load()
    wiped = 0
    for y in range(rect[1], rect[3] + 1):
        for x in range(rect[0], rect[2] + 1):
            if px[x, y] != PAGE_PINK:
                px[x, y] = PAGE_PINK
                wiped += 1
    return wiped


def render(text, size):
    """TEXT as (white fill mask, fill+outline mask), antialiased, tight."""
    font = ImageFont.truetype(FONT, size)
    fill = Image.new('L', (512, 64), 0)
    both = Image.new('L', (512, 64), 0)
    ImageDraw.Draw(fill).text((8, 8), text, font=font, fill=255)
    ImageDraw.Draw(both).text((8, 8), text, font=font, fill=255,
                              stroke_width=1, stroke_fill=255)
    box = both.getbbox()
    return (fill.crop(box), both.crop(box))


def compose(bg, fill, both):
    """Blue outline under a white fill, over the page colour."""
    fp = fill.load()
    bp = both.load()
    out = Image.new('RGB', both.size)
    op = out.load()
    for y in range(both.height):
        for x in range(both.width):
            a_fill = fp[x, y] / 255.0
            a_all = bp[x, y] / 255.0
            if a_all == 0:
                op[x, y] = bg
                continue
            base = tuple(bg[i] * (1 - a_all) + INK[i] * a_all
                         for i in range(3))
            op[x, y] = tuple(int(round(base[i] * (1 - a_fill) +
                                      WHITE[i] * a_fill)) for i in range(3))
    return out


def snap_to_palette(img, palette):
    """Map pixels onto the texture's own palette, as the encoder will."""
    cache = {}
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            col = px[x, y]
            if col not in cache:
                cache[col] = min(palette,
                                 key=lambda c: (2 * (c[0] - col[0]) ** 2 +
                                                4 * (c[1] - col[1]) ** 2 +
                                                (c[2] - col[2]) ** 2))
            px[x, y] = cache[col]


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--size', type=int, default=FONT_SIZE)
    ap.add_argument('--out', default=OUT)
    args = ap.parse_args(argv)

    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(rom.getFileByName(SOURCE), name=SOURCE)
    img = tex.to_image().convert('RGB')
    if img.size != (256, 192):
        raise SystemExit('%s decoded to %dx%d, not 256x192: the row grid and '
                         'column split need re-measuring'
                         % (SOURCE, img.width, img.height))

    # Every row is wiped, including the ?????? one, so the script owns the
    # whole grid and a re-run always starts from the retail kana.
    wiped = 0
    for col in ('L', 'R'):
        for row in range(ROWS):
            wiped += wipe(img, cell_rect(col, row))

    px = img.load()
    drawn = 0
    for col, row, text, jp in LINES:
        fill, both = render(text, args.size)
        layer = compose(PAGE_PINK, fill, both)
        if layer.width > MAX_W:
            raise SystemExit('%r is %d px wide at %d px, but a line may only '
                             'be %d px: shorten it or lower --size'
                             % (text, layer.width, args.size, MAX_W))

        x0, y0, x1, y1 = cell_rect(col, row)
        centre = LEFT_CENTRE if col == 'L' else RIGHT_CENTRE
        left = int(round(centre - layer.width / 2.0))
        if left < x0 or left + layer.width - 1 > x1:
            raise SystemExit('%r would run out of its column (x %d..%d)'
                             % (text, left, left + layer.width - 1))
        top = y0 + 1 + (ROW_H - 2 - layer.height) // 2

        lp = layer.load()
        for y in range(layer.height):
            for x in range(layer.width):
                colr = lp[x, y]
                if colr != PAGE_PINK:
                    px[left + x, top + y] = colr
                    drawn += 1
        print('  %s row %d  %-22s %3dpx wide, x %3d..%3d, y %3d..%3d'
              % (col, row, text, layer.width, left, left + layer.width - 1,
                 top, top + layer.height - 1))

    snap_to_palette(img, tex.palette)

    if not os.path.isdir(os.path.dirname(args.out)):
        os.makedirs(os.path.dirname(args.out))
    img.save(args.out)
    print('%s: %d retail px wiped, %d painted, %d lines at %d px'
          % (args.out, wiped, drawn, len(LINES), args.size))
    return 0


if __name__ == '__main__':
    sys.exit(main())
