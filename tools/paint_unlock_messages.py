"""Translate menu/re_unlock.tex - the unlock messages and the items card.

menu/re_unlock is a 256x192 texture holding three things on one sheet:

  * the message bank, twelve lines of kana down the left page (x 8..167);
  * the items-and-friends card line, cut into three boxes in the right
    pocket (x 168..242): the engine blits the segments in order, so they only
    read as one line when joined end to end;
  * the card's own (A) すます pill.

All of it is repainted in Comic Neue, in the retail ink #639CC6 (palette 5)
on the white page.  The message lines are replaced one for one - the engine
places each line itself, so the line count, the order and the bands stay put.
The card line is drawn ONCE as a 166 px line and cut at x 43 and x 91, which
is where the three boxes meet; painting each box on its own never lines up.

    python tools/paint_unlock_messages.py

Run after tools/extract_story_screens.py, which restores the retail picture.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw

from ntex_codec import NTex
from extract_story_screens import CARD_CHUNKS

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
BASE = 'menu/re_unlock'
OUT = os.path.join('translated images', 'story mode', 'screens', '09_unlock_messages.png')

WHITE = (255, 255, 255)
PINK = (247, 115, 132)        # palette 0, the page behind the card
INK = (99, 156, 198)          # palette 5, the ink of the retail kana
PILL = (247, 140, 156)        # the pill's face, one step off the page pink

PAGE = (8, 0, 168, 192)       # the white message page
FACE = 'ComicNeue-Regular.ttf'
SIZE = 15
MAX_W = 152
MAX_H = 13

# (centre y of the retail band, English) - one entry per retail line
LINES = [
    (8, 'New minigame'),
    (23, 'Cappuccino Game'),
    (40, 'Milk Game'),
    (56, 'Chiffon Game'),
    (71, 'Espresso Game'),
    (87, 'Mocha Game'),
    (104, 'Soccer'),
    (119, 'Whack-a-Mole'),
    (136, 'Treasure Hunt'),
    (152, 'is now unlocked !'),
    (168, 'You have unlocked'),
    (184, 'a new coloring!'),
]

CARD_TEXT = 'Items and friends'
CARD_SPLIT = (43, 91)         # cumulative widths of the three boxes
CARD_INK_TOP = 3

PILL_TEXT = 'Close'
PILL_BOX = (208, 35, 235, 45)     # the kana only, right of the (A) badge


def fit(text, max_w=MAX_W, max_h=MAX_H, start=SIZE):
    size = start
    while size > 6:
        face = L.font(FACE, size)
        w, h = L.text_size(text, face)
        if w <= max_w and h <= max_h:
            return size, face
        size -= 1
    return size, L.font(FACE, size)


def draw_centred(img, text, size, face, cx, cy, colour):
    """Draw `text` with its ink centred on (cx, cy)."""
    left, top, right, bottom = face.getbbox(text)
    x = cx - (right - left) // 2
    y = cy - (bottom - top) // 2
    ImageDraw.Draw(img).text((x - left, y - top), text, font=face, fill=colour)


def draw_card_line(img):
    """ONE 166 px line in ink, cut into the card's three boxes."""
    width = sum(x1 - x0 + 1 for x0, y0, x1, y1 in CARD_CHUNKS)
    height = max(y1 - y0 + 1 for x0, y0, x1, y1 in CARD_CHUNKS)
    size, face = fit(CARD_TEXT, max_w=width, max_h=height)
    line = Image.new('RGB', (width, height), WHITE)
    left, top, right, bottom = face.getbbox(CARD_TEXT)
    ImageDraw.Draw(line).text(
        ((width - (right - left)) // 2 - left, CARD_INK_TOP - top),
        CARD_TEXT, font=face, fill=INK)

    lp = line.load()
    px = img.load()
    drawn = 0
    sx = 0
    for x0, y0, x1, y1 in CARD_CHUNKS:
        w = x1 - x0 + 1
        for y in range(y1 - y0 + 1):
            for x in range(w):
                col = lp[sx + x, y]
                if col != WHITE and px[x0 + x, y0 + y] == WHITE:
                    px[x0 + x, y0 + y] = col
                    drawn += 1
        sx += w
    return size, drawn


def clear_kana(img):
    """Wipe the retail kana out of the card's three boxes."""
    px = img.load()
    wiped = 0
    for x0, y0, x1, y1 in CARD_CHUNKS:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if px[x, y] not in (WHITE, PINK):
                    px[x, y] = WHITE
                    wiped += 1
    return wiped


def repaint_pill(img):
    """Replace すます with "Close" on the card's pill, badge untouched."""
    x0, y0, x1, y1 = PILL_BOX
    px = img.load()
    wiped = 0
    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y] != PILL:             # glyph, antialias, all of it
                px[x, y] = PILL
                wiped += 1
    size, face = fit(PILL_TEXT, max_w=x1 - x0 - 2, max_h=y1 - y0 - 2, start=10)
    draw_centred(img, PILL_TEXT, size, face, (x0 + x1) // 2, (y0 + y1) // 2,
                 WHITE)
    return size, wiped


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(rom.getFileByName(BASE + '.tex'), name=BASE + '.tex')
    img = tex.to_image().convert('RGB')
    if img.size != (256, 192):
        raise SystemExit('%s decoded to %dx%d, not 256x192'
                         % (BASE, img.width, img.height))

    cleared = L.wipe(img, PAGE, WHITE)
    for cy, text in LINES:
        size, face = fit(text)
        draw_centred(img, text, size, face, (PAGE[0] + PAGE[2]) // 2, cy, INK)

    kana = clear_kana(img)
    card_size, drawn = draw_card_line(img)
    pill_size, pill_wiped = repaint_pill(img)
    L.snap(img, tex.palette)

    img.save(OUT)
    print('%-26s %d lines, page wiped %d px' % (os.path.basename(OUT),
                                                len(LINES), cleared))
    print('  card line  "%s" %d px, %d kana px wiped, %d drawn'
          % (CARD_TEXT, card_size, kana, drawn))
    print('  pill       "%s" %d px, %d kana px wiped'
          % (PILL_TEXT, pill_size, pill_wiped))
    return 0


if __name__ == '__main__':
    import lettering as L
    sys.exit(main())
