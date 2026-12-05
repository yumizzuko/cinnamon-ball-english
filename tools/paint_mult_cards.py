"""Translate the two "help arrives" cards (ev_MultCappuccino / ev_MultChiffon).

Both cards are the same layout: a white card on the pink page, four lines of
blue text with the character's own art drawn into the first line between the
two halves, and the (A) pill at the bottom right.  Retail reads
"カプチーノが たすけにきたよ！ちからをあわせて ボスをやっつけよう！".

The four lines are wiped back to card white and redrawn in Comic Neue Bold,
the same blue #639CC6 the kana used; the character art, the card border and
everything else stay.  The pill goes through pill_label, so its rim and badge
survive.

    python tools/paint_mult_cards.py     # build/story_cards/ev_Mult*.png

Rebuild with their --set-tiles lines in BUILD.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw, ImageFont

from ctb_codec import CellBank, assemble
from ntex_codec import NTex
import pill_label

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'story_cards')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')

WHITE = (255, 255, 255)
INK = (99, 156, 198)         # the kana's blue

# The art sits inside line 1, so that row is wiped as two halves.
# (left box, right box, left text, right text) then the three lower lines.
CARDS = {
    'ev_MultCappuccino': (
        (40, 30, 116, 52), (159, 30, 232, 52),
        'Cappuccino', 'is here',
        [(67, 77, 'to help you!'), (95, 105, 'Team up and'),
         (121, 132, 'beat the boss!')],
    ),
    'ev_MultChiffon': (
        (40, 30, 116, 52), (159, 30, 232, 52),
        'Chiffon', 'is here',
        [(67, 77, 'to help you!'), (95, 105, 'Team up and'),
         (121, 132, 'beat the boss!')],
    ),
}
TEXT_MAX = (96, 12)          # widest/tallest a half-line may be
CENTRE = 128


def mask_of(text, size, max_w, max_h):
    for cur in range(size, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        raw = Image.new('L', (240, 40), 0)
        ImageDraw.Draw(raw).text((0, 0), text, font=font, fill=255)
        m = raw.crop(raw.getbbox()).point(lambda v: 255 if v >= 100 else 0)
        if m.size[0] <= max_w and m.size[1] <= max_h:
            return m, cur
    raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for name, (lb, rb, ltext, rtext, lines) in CARDS.items():
        tp = 'pinball/event/' + name
        tex = NTex(bytes(rom.getFileByName(tp + '.tex')), name=tp)
        bank = CellBank(bytes(rom.getFileByName(tp + '.ctb')), name=tp)
        img = assemble(tex, bank).convert('RGB')
        draw = ImageDraw.Draw(img)

        for box in (lb, rb):
            draw.rectangle(box, fill=WHITE)
        for y0, y1, _t in lines:
            draw.rectangle((40, y0 - 1, 236, y1 + 1), fill=WHITE)

        px = img.load()
        left = [(x, y) for y in range(lb[1], lb[3] + 1) for x in range(lb[0], lb[2] + 1)
                if px[x, y] == INK]
        if left:
            raise SystemExit('%s: kana left in the first half at %r'
                             % (name, left[0]))

        def stamp(text, box, align):
            m, size = mask_of(text, 13, TEXT_MAX[0], TEXT_MAX[1])
            w, h = m.size
            if align == 'right':
                x = box[2] - w + 1
            elif align == 'left':
                x = box[0]
            else:
                x = CENTRE - w // 2
            y = box[1] + (box[3] - box[1] + 1 - h) // 2
            st = Image.new('L', img.size, 0)
            st.paste(m, (x, y))
            img.paste(INK, (0, 0) + img.size, st)
            print('  %-10s %-14r size %2d at %d,%d' % (name, text, size, x, y))

        stamp(ltext, lb, 'right')
        stamp(rtext, rb, 'left')
        for y0, y1, text in lines:
            stamp(text, (40, y0, 236, y1), 'centre')

        size, wbox, at = pill_label.paint(img, 'NEXT', 12)
        print('  %-10s pill NEXT %d px at %d,%d' % (name, size, at[0], at[1]))

        dst = os.path.join(OUT, name + '.png')
        img.save(dst)
        print('%s: %dx%d -> %s' % (name, img.width, img.height, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main())
