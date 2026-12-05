"""Paint the sweets-album names in English (menu/sa_si000..100.tex).

Each plate is a 256x80 4bpp picture: a rounded pink band at the top holding
the sweet's name in kana, and a white framed card below it (that is where the
game draws the sweet itself).  The kana is art, not a text bank, so the English
is drawn with a desktop face into the band's own colours (light-blue body, white
rim, the retail look) and the plate's palette is kept byte for byte.

Plate 000 is the locked entry (retail shows six question marks); it is left
untouched.

    python tools/paint_sweet_names.py            # all plates -> build/sweet_names/
    python tools/paint_sweet_names.py --ids 1,75  # just these
"""
import argparse
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from ntex_codec import NTex
import lettering as L

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets '
                   'Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'sweet_names')
FACE = 'CherryBombOne-Regular.ttf'

RIM = (255, 255, 255)          # palette: the rim of every glyph
BODY = (140, 181, 214)         # palette: the light-blue body
MAX_W = 224
MAX_H = 18

NAMES = {
    0: None,                    # locked in the retail ROM
    1: 'Cinnamon Roll',
    2: 'Shortcake',
    3: 'Chocolate Cake',
    4: 'Matcha Cake',
    5: 'Cheesecake',
    6: 'Mont Blanc',
    7: 'Rare Cheesecake',
    8: 'Tiramisu',
    9: 'Mille-feuille',
    10: 'Sweet Potato',
    11: 'Cupcake',
    12: 'Strawberry Cupcake',
    13: 'Choco Cupcake',
    14: 'Matcha Cupcake',
    15: 'Banana Cupcake',
    16: 'Almond Cookie',
    17: 'Choco Cookie',
    18: 'Chocolate Chip Cookie',
    19: 'Matcha Cookie',
    20: 'Ginger Cookie',
    21: 'Vanilla Ice Cream',
    22: 'Strawberry Ice Cream',
    23: 'Chocolate Ice Cream',
    24: 'Matcha Ice Cream',
    25: 'Cookie Sandwich Ice Cream',
    26: 'Anpan',
    27: 'Cream Bun',
    28: 'Melon Bun',
    29: 'Choco Croissant',
    30: 'Coffee Roll',
    31: 'Eclair',
    32: 'Strawberry Eclair',
    33: 'White Eclair',
    34: 'Strawberry Tart',
    35: 'Banana Tart',
    36: 'Donut',
    37: 'Chocolate Donut',
    38: 'Strawberry Donut',
    39: 'Coconut Donut',
    40: 'Caramel Donut',
    41: 'Strawberry Crepe',
    42: 'Marron Crepe',
    43: 'Blueberry Crepe',
    44: 'Choco Banana Crepe',
    45: 'Mille Crepe',
    46: 'Cream Puff',
    47: 'Choco Cream Puff',
    48: 'Strawberry Cream Puff',
    49: 'Pudding',
    50: 'Pudding a la Mode',
    51: 'Bavarois',
    52: 'Orange Bavarois',
    53: 'Strawberry Bavarois',
    54: 'Coffee Jelly',
    55: 'Orange Jelly',
    56: 'Apple Pie',
    57: 'Strawberry Pie',
    58: 'Banana Pie',
    59: 'Cherry Pie',
    60: 'Pumpkin Pie',
    61: 'Chiffon Cake',
    62: 'Strawberry Chiffon',
    63: 'Choco Chiffon',
    64: 'Banana Chiffon',
    65: 'Matcha Chiffon',
    66: 'Chocolate Parfait',
    67: 'Strawberry Parfait',
    68: 'Fruit Parfait',
    69: 'Matcha Parfait',
    70: 'Pudding Parfait',
    71: 'Apple',
    72: 'Cherry',
    73: 'Pear',
    74: 'Orange',
    75: 'Grapefruit',
    76: 'Grapes',
    77: 'Persimmon',
    78: 'Strawberry',
    79: 'Banana',
    80: 'Lemon',
    81: 'Peach',
    82: 'Papaya',
    83: 'Pineapple',
    84: 'Melon',
    85: 'Watermelon',
    86: 'Orange Juice',
    87: 'Strawberry Juice',
    88: 'Grape Juice',
    89: 'Cream Soda',
    90: 'Tropical Juice',
    91: 'Almond Tofu',
    92: 'Strawberry Shaved Ice',
    93: 'Melon Shaved Ice',
    94: 'Sweet Potato Yokan',
    95: 'Chestnut Yokan',
    96: 'Anmitsu',
    97: 'Oshiruko',
    98: 'Daifuku',
    99: 'Strawberry Daifuku',
    100: 'Sanshoku Dango',
}


def band_frame(img):
    """Height of the pink name band: the first row of the white card."""
    px = img.load()
    for y in range(img.height):
        white = sum(1 for x in range(img.width)
                    if px[x, y] >= (250, 250, 250))
        if white > img.width // 2:
            return y
    return img.height // 3


def pick_size(text, max_w, max_h, lo=9, hi=30):
    best = None
    for size in range(lo, hi + 1):
        w, h = L.text_size(text, L.font(FACE, size))
        if w <= max_w and h <= max_h:
            best = size
    if best is None:
        raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))
    return best


def fit(text, max_w, max_h, lo=8, hi=26):
    """Largest size whose ink box fits, measured on the sprite itself."""
    for size in range(hi, lo - 1, -1):
        sprite = L.layered_text(text, FACE, size, RIM, BODY,
                                [None] * len(text), L.PINK,
                                rim_w=1, body_w=2)
        if sprite.width <= max_w and sprite.height <= max_h:
            return sprite
    raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))


def paint(tex, img, text):
    band = band_frame(img)
    wiped = L.wipe(img, (0, 0, img.width, band), L.PINK)
    sprite = fit(text, MAX_W, band - 3)
    x = (img.width - sprite.width) // 2
    y = max(0, (band - sprite.height) // 2)
    img.paste(sprite, (x, y))
    L.snap(img, tex.palette)
    return sprite.size, sprite.size, (x, y), band, wiped


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ids', default=None,
                    help='comma separated plate numbers (default: all)')
    args = ap.parse_args()
    ids = ([int(v) for v in args.ids.split(',')] if args.ids
           else sorted(NAMES))
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    for i in ids:
        name = NAMES.get(i)
        if not name:
            print('sa_si%03d  (locked, left as the retail art)' % i)
            continue
        base = 'menu/sa_si%03d' % i
        tex = NTex(rom.getFileByName(base + '.tex'), name=base + '.tex')
        img = tex.to_image().convert('RGB')
        ink, _unused, pos, frame, wiped = paint(tex, img, name)
        out = os.path.join(OUT, 'sa_si%03d.png' % i)
        img.save(out)
        print('%-10s %-26s ink %3dx%2d at (%3d,%2d)  band ends %d, '
              '%d px wiped' % ('sa_si%03d' % i, name, ink[0], ink[1],
                               pos[0], pos[1], frame, wiped))
    return 0


if __name__ == '__main__':
    sys.exit(main())
