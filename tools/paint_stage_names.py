"""Paint the stage-name word bank (menu/hb_03.tex) in English.

menu/hb_03.tex is a word bank, not a screenshot: 19 stage names, one per
16-px row, in two columns (12 rows on the left, 7 on the right).  The engine
blits one row at a time, so a translation just has to stay inside its row and
its column - the retail kana are centred on x 47.5 (left) and x 152 (right).

The lettering copies the repaints that were already done by hand for
menu/ds_03.tex (translated images/04_word_atlas.png, whose left column is the
same list): Cherry Bomb One, white fill, a 1 px blue outline, each line
centred in its row.  The outline is the texture's own ink #639CC6, the
nearest palette entry to the #6E9CB3 the hand repaints used.

    python tools/paint_stage_names.py                  # writes the picture
    python tools/paint_stage_names.py --size 12 --out ...

The script wipes every non-background pixel out of each row cell before it
draws, so it is idempotent and always starts from the retail kana, whatever
state the PNG is in.  Rebuild with the --set line in BUILD.txt.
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
SOURCE = 'menu/hb_03.tex'
OUT = os.path.join('translated images', 'story mode', 'screens', '10_stage_names.png')
FONT = os.path.join('fonts', 'CherryBombOne-Regular.ttf')
FONT_SIZE = 12

PAGE_PINK = (247, 115, 132)   # palette 0, the page behind the words
WHITE = (255, 255, 255)
INK = (99, 156, 198)          # palette 5, the blue of the retail outline

ROW_H = 16
LEFT_CENTRE = 47.5
RIGHT_CENTRE = 152.0
COL_SPLIT = 104               # right column starts here; left ink ends at 93

# (column, row, text).  Left column 12 rows, right column 7.
LINES = [
    ('L', 0,  'Ranch'),             # ぼくじょう
    ('L', 1,  'Capuccino House'),   # カプチーノのいえ
    ('L', 2,  'Forest'),            # もり
    ('L', 3,  'Library'),           # としょかん
    ('L', 4,  'School'),            # ガッコウ
    ('L', 5,  'Ski Resort'),        # スキーじょう
    ('L', 6,  'Magic Shop'),        # マジックショップ
    ('L', 7,  'Park'),              # こうえん
    ('L', 8,  'Toy Shop'),          # おもちゃや
    ('L', 9,  'Faraway Land'),      # がいこく
    ('L', 10, 'Capuccino Game'),    # カプチーノゲーム
    ('L', 11, 'Mocha Game'),        # モカゲーム
    ('R', 0,  'Chiffon Game'),      # シフォンゲーム
    ('R', 1,  'Espresso Game'),     # エスプレッソゲーム
    ('R', 2,  'Milk Game'),         # みるくゲーム
    ('R', 3,  'Soccer'),            # サッカー
    ('R', 4,  'Whack-a-Mole'),      # もぐらたたき
    ('R', 5,  'Treasure Hunt'),     # たからぼこ
    ('R', 6,  '??????'),            # ??????   (stays as question marks)
]


def cell_rect(col, row):
    """The area a row may paint in: its 16-px strip, inside its column."""
    x0, x1 = (0, COL_SPLIT - 1) if col == 'L' else (COL_SPLIT, 255)
    return x0, row * ROW_H, x1, row * ROW_H + ROW_H - 1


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

    # Every cell is wiped, including the ?????? row, so the script owns the
    # whole sheet and a re-run always starts from the retail kana.
    wiped = 0
    for col in ('L', 'R'):
        for row in range(12 if col == 'L' else 7):
            wiped += wipe(img, cell_rect(col, row))

    px = img.load()
    drawn = 0
    for col, row, text in LINES:
        fill, both = render(text, args.size)
        layer = compose(PAGE_PINK, fill, both)

        x0, y0, x1, y1 = cell_rect(col, row)
        centre = LEFT_CENTRE if col == 'L' else RIGHT_CENTRE
        left = int(round(centre - layer.width / 2.0))
        left = max(x0, min(left, x1 + 1 - layer.width))
        top = y0 + 1 + (ROW_H - 2 - layer.height) // 2

        lp = layer.load()
        for y in range(layer.height):
            for x in range(layer.width):
                colr = lp[x, y]
                if colr != PAGE_PINK:
                    px[left + x, top + y] = colr
                    drawn += 1
        print('  %s row %2d  %-16s %3dpx wide, x %3d..%3d, y %3d..%3d'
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
