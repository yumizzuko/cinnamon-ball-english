"""Paint the word inside the (A) NEXT pill that the event cards carry.

Every rule/tutorial card in the game blits the same 40x16 pill: a rounded
pink lozenge with a 1 px #639CC6 rim, the (A) badge on the left, and the word
on the right.  The pill is retail art, so only the word is repainted - but the
word area has to stop at the rim, or the rounded end turns into a flat pink
tag and the card reads as a broken label.

    paint(img, 'NEXT', 12)   # finds the pill, wipes the word, draws the text

The script measures the pill from the picture instead of trusting a hard-coded
box: pill fill #F78C9C gives the lozenge, the rim sits one pixel outside it,
the badge is the bright cluster at its left, and the word goes in the space
between the badge and the right-hand rim, with a one-pixel margin all round.
A box that would touch a rim pixel is a bug, so it raises instead of painting.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'fonts', 'ComicNeue-Bold.ttf')

PILL = (247, 140, 156)       # the lozenge
RIM = (99, 156, 198)         # its 1 px outline
WHITE = (255, 255, 255)
WORD_DX = 13                 # pill left edge -> first free column


def find(img):
    """(x0, y0, x1, y1) of the pill fill, or None when there is no pill."""
    px = img.load()
    pts = [(x, y) for y in range(img.height) for x in range(img.width)
           if px[x, y] == PILL]
    if not pts:
        return None
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


def word_box(img):
    """The area right of the (A) badge, clear of the rim on every side."""
    box = find(img)
    if box is None:
        raise SystemExit('pill_label: no (A) pill on this picture')
    x0, y0, x1, y1 = box
    px = img.load()
    left = x0 + WORD_DX               # the badge ring ends before this column
    right, top, bottom = x1 - 1, y0 + 1, y1 - 1
    for yy in range(top, bottom + 1):
        for xx in range(left, right + 1):
            if px[xx, yy] == RIM:
                raise SystemExit(
                    'pill_label: the word box x %d..%d y %d..%d would paint '
                    'over the pill rim at %d,%d'
                    % (left, right, top, bottom, xx, yy))
    return left, top, right, bottom


def paint(img, text, max_size=12, ink=WHITE):
    """Wipe the pill's word and draw `text` there; returns (size, box)."""
    left, top, right, bottom = word_box(img)
    max_w, max_h = right - left + 1, bottom - top + 1

    ImageDraw.Draw(img).rectangle((left, top, right, bottom), fill=PILL)

    mask = size = None
    for cur in range(max_size, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        l, t, r, b = font.getbbox(text)
        w, h = r - l, b - t
        if w <= max_w and h <= max_h:
            m = Image.new('L', (w + 2, h + 2), 0)
            ImageDraw.Draw(m).text((1 - l, 1 - t), text, font=font, fill=255)
            mask, size = m.point(lambda v: 255 if v >= 100 else 0), cur
            mask = mask.crop(mask.getbbox())
            break
    if mask is None:
        raise SystemExit('pill_label: %r does not fit %dx%d'
                         % (text, max_w, max_h))

    ox = left + (max_w - mask.width) // 2
    oy = top + (max_h - mask.height) // 2
    st = Image.new('L', img.size, 0)
    st.paste(mask, (ox, oy))
    img.paste(ink, (0, 0) + img.size, st)
    return size, (left, top, right, bottom), (ox, oy)
