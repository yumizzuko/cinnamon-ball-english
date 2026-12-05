"""Translate the remaining full-screen event cards.

Three families were still retail Japanese, all 256x128 tile atlases:

  ev_gameover        ゲームオーバー            -> GAME OVER
  ev_mg0Nunlock      "Friends Game N is now playable", 8 cards
  ev_miniscoremenu   スコア (label of the mini-game score card) -> SCORE

The cards are white (or pink) plates, so each text band is wiped back to the
plate colour and redrawn in Comic Neue Bold with the palette the original
used: blue #4A84FF for the unlock cards, orange #F7BD7B for the numbers and
the score label, lemon #FFFFB5 with a #6B84FF keyline for GAME OVER.

    python tools/paint_event_cards.py   -> build/event_cards/*.png

Rebuild with the matching --set-tiles lines in BUILD.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from ctb_codec import CellBank, assemble
from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'event_cards')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')

PINK = (247, 115, 132)
CARD = (247, 255, 247)
BLUE = (74, 132, 255)
ORANGE = (247, 189, 123)
LEMON = (255, 255, 181)
RIM = (107, 132, 255)


def mask(text, size, max_w, max_h):
    """Ink-only alpha mask of text, shrunk until it fits the box."""
    for cur in range(size, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        raw = Image.new('L', (400, 60), 0)
        ImageDraw.Draw(raw).text((0, 0), text, font=font, fill=255)
        m = raw.crop(raw.getbbox()).point(lambda v: 255 if v >= 110 else 0)
        if m.size[0] <= max_w and m.size[1] <= max_h:
            return m, cur
    raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))


def stamp(img, m, x, y, colour):
    st = Image.new('L', img.size, 0)
    st.paste(m, (x, y))
    img.paste(colour, (0, 0) + img.size, st)


def centred(img, text, cy, colour, size=13, max_w=180, max_h=14, cx=128):
    m, used = mask(text, size, max_w, max_h)
    x = cx - m.size[0] // 2
    y = cy - m.size[1] // 2
    stamp(img, m, x, y, colour)
    return used, (x, y, m.size)


def pair(img, left, right, cy, colour_l, colour_r, size=13, max_w=170,
         max_h=14, cx=128, gap=3):
    """Two runs on one line, centred together (used for 'Game' + orange N)."""
    parts = []
    for text in (left, right):
        m, used = mask(text, size, max_w, max_h)
        parts.append((m, used))
    total = sum(p[0].size[0] for p in parts) + gap * (len(parts) - 1)
    h = max(p[0].size[1] for p in parts)
    x = cx - total // 2
    for (m, used), colour in zip(parts, (colour_l, colour_r)):
        stamp(img, m, x, cy - m.size[1] // 2, colour)
        x += m.size[0] + gap
    return size, (cx - total // 2, cy - h // 2, total, h)


def load(rom, name):
    tp = 'pinball/event/' + name
    tex = NTex(bytes(rom.getFileByName(tp + '.tex')), name=tp)
    bank = CellBank(bytes(rom.getFileByName(tp + '.ctb')), name=tp)
    return assemble(tex, bank).convert('RGB')


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)

    def save(img, name):
        dst = os.path.join(OUT, name + '.png')
        img.save(dst)
        print('%-18s -> %s' % (name, dst))

    # 1. GAME OVER -------------------------------------------------------
    img = load(rom, 'ev_gameover')
    ImageDraw.Draw(img).rectangle((20, 0, 236, 44), fill=PINK)
    d = ImageDraw.Draw(img)
    size = 34
    while size > 10:
        f = ImageFont.truetype(FONT, size)
        w = d.textlength('GAME OVER', font=f)
        if w + 6 <= 212:
            break
        size -= 1
    d.text((128, 19), 'GAME OVER', font=f, fill=LEMON, anchor='mm',
           stroke_width=2, stroke_fill=RIM)
    print('gameover   GAME OVER %d px, %d wide' % (size, int(w)))
    save(img, 'ev_gameover')

    # 2. mini-game score card: スコア -> SCORE --------------------------
    img = load(rom, 'ev_miniscoremenu')
    ImageDraw.Draw(img).rectangle((30, 30, 92, 50), fill=CARD)
    f = ImageFont.truetype(FONT, 12)
    ImageDraw.Draw(img).text((36, 41), 'SCORE', font=f, fill=ORANGE,
                             anchor='lm')
    print('miniscore  SCORE 12 px, %d wide' % int(ImageDraw.Draw(img)
                                                 .textlength('SCORE', font=f)))
    save(img, 'ev_miniscoremenu')

    # 3. the eight unlock cards -----------------------------------------
    for n in range(1, 9):
        name = 'ev_mg%02dunlock' % n
        img = load(rom, name)
        ImageDraw.Draw(img).rectangle((30, 16, 228, 70), fill=CARD)
        used, at = pair(img, 'Friends Game', str(n), 34, BLUE, ORANGE,
                        max_w=160, max_h=12)
        print('%s  Friends Game %d %d px at %r' % (name, n, used, at))
        used, at = centred(img, 'is now unlocked!', 52, BLUE,
                           max_w=160, max_h=12)
        print('                            line 2 %d px at %r' % (used, at))
        save(img, name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
