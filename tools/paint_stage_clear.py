"""Paint "STAGE CLEAR!" into pinball/event/ev_stageclear.tex.

ev_stageclear is a 128x232 tile atlas whose cell bank draws a 256x160 picture:
the same eight kana, four times over, on a 42 px pitch (the screen picks one of
the rows; the exported picture stacks them).  All four rows are byte-identical,
so the English is drawn once and stamped into each.

Retail lettering, per glyph: a 2 px blue rim #4A84FF, a white body, and one
inner colour that cycles pink #EF94C6, yellow #E7E76B, lavender #A5BDFF -
ス pink, テ yellow, ー lavender, ジ pink, ...  The English keeps that cycle
letter by letter, so no two neighbours share a colour.

    python tools/paint_stage_clear.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom

from ctb_codec import CellBank, assemble
from ntex_codec import NTex
import lettering as L

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
BASE = 'pinball/event/ev_stageclear'
OUT = os.path.join('translated images', 'story mode', 'screens', '05_stage_clear.png')

TEXT = 'STAGE CLEAR!'
FACE = 'CherryBombOne-Regular.ttf'
RIM = (74, 132, 255)              # palette: the blue rim
BODY = (255, 255, 255)            # palette: the white body
INNER = [(239, 148, 198),         # palette: pink
         (231, 231, 107),         # palette: yellow
         (165, 189, 255)]         # palette: lavender

PITCH = 42                        # the four rows' pitch
BAND_H = 42
MAX_W = 232                       # retail ink runs x 9..242
MAX_H = 30
CENTRE_X = 125                    # centre of the retail text block
INK_TOP = 1                       # ink starts at y 2 in every band


def pick_size(text, face_name, max_w, max_h, lo=18, hi=56):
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

    wiped = L.wipe(img, (0, 0, img.width, BAND_H * 4), L.PINK)

    size = pick_size(TEXT, FACE, MAX_W, MAX_H)
    cores = [INNER[i % 3] for i in range(len(TEXT))]
    sprite = L.layered_text(TEXT, FACE, size, RIM, BODY, cores, L.PINK,
                            rim_w=1, body_w=2)
    x = CENTRE_X - sprite.width // 2
    for row in range(4):
        img.paste(sprite, (x, row * PITCH + INK_TOP))
    L.snap(img, tex.palette)

    img.save(OUT)
    print('%-22s "%s" %d px, ink %dx%d at (%d,%d), 4 rows on a %d px pitch, '
          '%d retail px wiped'
          % (os.path.basename(OUT), TEXT, size, sprite.width,
             sprite.height, x, INK_TOP, PITCH, wiped))
    return 0


if __name__ == '__main__':
    sys.exit(main())
