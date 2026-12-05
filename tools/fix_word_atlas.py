"""Replace the last Japanese word on the menu word sheet: hajime kara -> NEW GAME.

"translated images/04_word_atlas.png" still carries the retail はじめから at
x 2..112, y 234..254.  The bookmark screen blits that sprite into the empty
right half of all three save rows, so every row still shows Japanese.

This repaints only that corner of the sheet: the old sprite is cleared to the
transparent matte, then NEW GAME is drawn in the sheet's own style - ink
#8CB5CE with a 1 px white keyline - inside the same box, so the rest of the
sheet (all the English work) is untouched.

    python tools/fix_word_atlas.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nds_repack import RomImage
from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
SRC = os.path.join(ROOT, 'translated images', '04_word_atlas.png')
OUT = os.path.join(ROOT, 'build', 'word_atlas')
FONT = None
for name in ('segoeui.ttf', 'seguisb.ttf', 'segoeuib.ttf'):
    cand = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', name)
    if os.path.exists(cand):
        FONT = cand
        break
if FONT is None:
    raise SystemExit('no Segoe UI font found in %s' % os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts'))
MATTE = (247, 115, 132)     # palette index 0 = not drawn
INK = (140, 181, 206)       # #8CB5CE, the sheet's own ink
KEYLINE = (255, 255, 255)
BOX = (2, 233, 112, 255)    # x0, y0, x1, y1 cleared before drawing
# The save screen also draws the placard's end-caps from this same sheet:
# the 64x32 blocks in the x 176..239 column at (176,160) and (176,192).  BG1
# puts both halves at the ends of the "Choose a save" plate, and each frame
# still carries the retail kana stroke that sat between the wing and the
# plate (the tail of the old しおりをえらんでね line).  On the kana placard it
# blended in; behind the narrower English line it shows as blue bars at the
# ends of the text - and because the wings flap, a different frame's stroke
# pops in and out.  Clear the plate interior of every frame to plate white.
PLACARD_SEAM = (
    (202, 168, 213, 186),   # wings-up frame
    (203, 201, 212, 220),   # wings-down frame
)
# The engine draws this label through a fixed window: the BG1 tilemap uses
# atlas tiles 962..973 / 994..1005, i.e. sheet x 16..111, y 240..255.  Anything
# outside that rectangle never reaches the screen.  The first builds drew the
# text at x 8..104 / y 237..249 and lost the top rows; the next at x 12..99,
# y 239..250 still had the N's left stem cut off at x 12..15, which is why it
# read "VEW GAME".  Draw inside the real window and centre there.
SAFE = (16, 240, 111, 255)  # x0, y0, x1, y1 the letters must stay inside
SIZES = (19, 18, 17, 16, 15)  # largest size whose glyphs fit SAFE wins
THRESHOLD = 140  # the DS art is crisp: no antialias, two colours only
WORD = 'NEW GAME'

os.makedirs(OUT, exist_ok=True)
img = Image.open(SRC).convert('RGB')
ImageDraw.Draw(img).rectangle(BOX, fill=MATTE)
for _rect in PLACARD_SEAM:
    ImageDraw.Draw(img).rectangle(_rect, fill=KEYLINE)

sx0, sy0, sx1, sy1 = SAFE
safe_w, safe_h = sx1 - sx0 + 1, sy1 - sy0 + 1
mask = None
SIZE = None
for size in SIZES:
    font = ImageFont.truetype(FONT, size)
    raw = Image.new('L', (256, 40), 0)
    ImageDraw.Draw(raw).text((0, 0), WORD, font=font, fill=255)
    cand = raw.crop(raw.getbbox()).point(lambda v: 255 if v >= THRESHOLD else 0)
    if cand.size[0] <= safe_w and cand.size[1] <= safe_h:
        mask, SIZE = cand, size
        break
if mask is None:
    raise SystemExit('%r does not fit the safe box at any size' % WORD)
w, h = mask.size

# 1 px keyline = the glyph mask dilated by one pixel in the 8 directions
key = mask.copy()
px = key.load()
src = mask.load()
for y in range(h):
    for x in range(w):
        if not src[x, y]:
            continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    px[nx, ny] = 255

x0 = sx0 + (safe_w - w) // 2
y0 = sy0 + (safe_h - h) // 2
kkey = Image.new('L', (256, 256), 0)
kkey.paste(key, (x0, y0))
kink = Image.new('L', (256, 256), 0)
kink.paste(mask, (x0, y0))
img.paste(KEYLINE, (0, 0, 256, 256), kkey)
img.paste(INK, (0, 0, 256, 256), kink)

# ---------------------------------------------------------------------------
# THE STAGE-NAME COLUMN, left of the page (x 16..108, one name per 16-px row).
# The hand repaint only reached the first three rows - Ranch, Cappuccino House
# and Forest - and rows 3..9 were still the retail kana.  The bookmark screen
# blits a row from here, so a save slot still showed Japanese.  Same style as
# the rows above them: white letters, a 1 px ink keyline, one line per row.
NAMES = (
    (3, 'Library'),        # としょかん
    (4, 'School'),         # ガッコウ
    (5, 'Ski Resort'),     # スキーじょう
    (6, 'Magic Shop'),     # マジックショップ
    (7, 'Park'),           # こうえん
    (8, 'Toy Shop'),       # おもちゃや
    (9, 'Faraway Land'),   # がいこく
)
NAME_FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')
NAME_LEFT, NAME_RIGHT = 16, 108   # the widest retail row ends at x 105
ROW_H = 16
NAME_INK = (99, 156, 198)         # palette 5, the blue of the rows above

# THE DELETE PROMPT (white plate along the bottom of the sheet).  Its text was
# two lines - "DELETE" over "DATA?" - and the popup shows the first one only,
# centred over a plate that is much wider than the word, so it read as a short
# word pushed to the left.  One line, "DELETE DATA?", centred on the plate
# (x 0..134) reads right and fills the space.
DELETE_BOX = (2, 160, 116, 192)   # both old text lines, above Yes/No
DELETE_TEXT = 'DELETE DATA?'
DELETE_CENTRE = 67                # middle of the 0..134 plate
DELETE_TOP = 163


def glyphs(text, font_path, sizes, max_w, max_h):
    """The text as a 1-bit mask that fits, at the largest size that does."""
    for size in sizes:
        font = ImageFont.truetype(font_path, size)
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
    """The glyph mask dilated by one pixel: a 1 px keyline."""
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


def stamp(mask, x, y, fill, under=None, under_fill=None):
    layer = Image.new('L', (256, 256), 0)
    layer.paste(mask, (x, y))
    img.paste(fill, (0, 0, 256, 256), layer)


for row, text in NAMES:
    top = row * ROW_H
    ImageDraw.Draw(img).rectangle((6, top, NAME_RIGHT + 4, top + ROW_H - 1),
                                  fill=MATTE)
    m, size = glyphs(text, NAME_FONT, (13, 12, 11, 10, 9, 8),
                     NAME_RIGHT - NAME_LEFT + 1, ROW_H - 2)
    w, h = m.size
    x, y = NAME_LEFT, top + (ROW_H - h) // 2
    stamp(grow(m), x, y, NAME_INK)
    stamp(m, x, y, KEYLINE)
    print('%-14s size %2d ink x %3d..%3d  y %3d..%3d'
          % (text, size, x, x + w - 1, y, y + h - 1))

ImageDraw.Draw(img).rectangle(DELETE_BOX, fill=KEYLINE)
m, size = glyphs(DELETE_TEXT, NAME_FONT, (13, 12, 11, 10, 9), 100, 11)
w, h = m.size
dx, dy = DELETE_CENTRE - w // 2, DELETE_TOP + (13 - h) // 2
stamp(m, dx, dy, NAME_INK)
print('%-14s size %2d ink x %3d..%3d  y %3d..%3d (centre %d)'
      % (DELETE_TEXT, size, dx, dx + w - 1, dy, dy + h - 1, DELETE_CENTRE))

# ---------------------------------------------------------------------------
# THE MODE VALUES under the MODES label (x 110..175): the save-slot placard
# blits one of these three rows, and the hand repaint never reached them - the
# retail kana for EASY / NORMAL / HARD (かんたん / ふつう / むずかしい) were
# still on the sheet, so a save slot showed Japanese beside MODES.
# Cherry Bomb One, white with the same 1 px ink keyline as the names above.
def spaced(text, font_path, size, gap=2):
    """`text` drawn letter by letter with `gap` px between, as a 1-bit mask."""
    font = ImageFont.truetype(font_path, size)
    parts = []
    for ch_ in text:
        raw = Image.new('L', (48, 48), 0)
        ImageDraw.Draw(raw).text((0, 0), ch_, font=font, fill=255)
        box = raw.getbbox()
        parts.append(raw.crop(box).point(lambda v: 255 if v >= THRESHOLD
                                         else 0))
    w = sum(m.size[0] for m in parts) + gap * (len(parts) - 1)
    h = max(m.size[1] for m in parts)
    out = Image.new('L', (w, h), 0)
    ox = 0
    for m in parts:
        out.paste(m, (ox, h - m.size[1]))
        ox += m.size[0] + gap
    return out


MODES = (
    (160, 177, 'EASY'),
    (177, 193, 'NORMAL'),
    (193, 209, 'HARD'),
)
MODE_FONT = os.path.join(ROOT, 'fonts', 'CherryBombOne-Regular.ttf')
MODE_LEFT, MODE_RIGHT = 110, 175

for my0, my1, text in MODES:
    ImageDraw.Draw(img).rectangle((MODE_LEFT - 1, my0, MODE_RIGHT, my1),
                                  fill=MATTE)
    m = size = None
    for cur in (12, 11, 10, 9):
        cand = spaced(text, MODE_FONT, cur)
        if cand.size[0] <= MODE_RIGHT - MODE_LEFT + 1 and cand.size[1] <= 11:
            m, size = cand, cur
            break
    if m is None:
        raise SystemExit('%r does not fit the mode strip' % text)
    w, h = m.size
    mx = MODE_LEFT + (MODE_RIGHT - MODE_LEFT + 1 - w) // 2
    my = my0 + (my1 - my0 + 1 - h) // 2
    stamp(grow(m), mx, my, NAME_INK)
    stamp(m, mx, my, KEYLINE)
    print('%-14s size %2d ink x %3d..%3d  y %3d..%3d'
          % (text, size, mx, mx + w - 1, my, my + h - 1))

dst = os.path.join(OUT, '04_word_atlas.png')
img.save(dst)
print('%s: %dx%d at size %d, ink at x %d..%d, y %d..%d (safe box %d..%d / %d..%d) -> %s'
      % (WORD, w, h, SIZE, x0, x0 + w - 1, y0, y0 + h - 1, sx0, sx1, sy0, sy1, dst))
