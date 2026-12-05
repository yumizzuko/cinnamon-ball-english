"""Paint "GOT SWEET!" into pinball/event/ev_sweetsget.tex.

The banner is a 128x72 tile atlas; the screen (256x192) is assembled from it by
ev_sweetsget.ctb, so the picture is edited as a whole and the tiles are rebuilt
when it goes back (nds_repack.py --set-tiles).

Retail lettering: eight kana in a rounded bubble face - a 2 px blue rim
#00B5D6, a pale-yellow body #FFFFB5, and an orange #FFB542 accent inside some
of the letters - with little sweet sprites sprinkled on top.  The English
keeps the layers and the font's own colours; the sprites are drawn over the
kana and cannot be separated from their outlines, so they go with the old
lettering (the banner then carries the words alone).

    python tools/paint_sweets_get.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image

from ctb_codec import CellBank, assemble
from ntex_codec import NTex
import lettering as L

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
BASE = 'pinball/event/ev_sweetsget'
OUT = os.path.join('translated images', 'story mode', 'screens', '04_sweets_get.png')

TEXT = 'GOT SWEET!'
FACE = 'CherryBombOne-Regular.ttf'
RIM = (0, 181, 214)           # palette: the blue rim of every letter
BODY = (255, 255, 181)        # palette: the pale-yellow body
ACCENT = (255, 181, 66)       # palette: the orange inside some letters
MAX_W = 204                   # retail ink runs x 8..216, y 16..47
MAX_H = 32
CENTRE_X = 112                # centre of the retail text block
INK_TOP = 16


def pick_size(text, face_name, max_w, max_h, lo=18, hi=56):
    """Largest size whose ink fits the box."""
    best = None
    for size in range(lo, hi + 1):
        face = L.font(face_name, size)
        w, h = L.text_size(text, face)
        if w <= max_w and h <= max_h:
            best = size
    if best is None:
        raise SystemExit('%r does not fit %dx%d in %s'
                         % (text, max_w, max_h, face_name))
    return best


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(rom.getFileByName(BASE + '.tex'), name=BASE + '.tex')
    bank = CellBank(rom.getFileByName(BASE + '.ctb'), name=BASE + '.ctb')
    img = assemble(tex, bank).convert('RGB')

    wiped = L.wipe(img, (0, 0, img.width, 60), L.PINK)

    size = pick_size(TEXT, FACE, MAX_W, MAX_H)
    cores = [ACCENT if i % 2 == 0 else None for i in range(len(TEXT))]
    sprite = L.layered_text(TEXT, FACE, size, RIM, BODY, cores, L.PINK,
                            rim_w=1, body_w=2)
    x = CENTRE_X - sprite.width // 2
    img.paste(sprite, (x, INK_TOP))
    L.snap(img, tex.palette)

    img.save(OUT)
    print('%-22s "%s" %d px, ink %dx%d at (%d,%d), %d retail px wiped'
          % (os.path.basename(OUT), TEXT, size, sprite.width,
             sprite.height, x, INK_TOP, wiped))
    return 0


if __name__ == '__main__':
    sys.exit(main())
