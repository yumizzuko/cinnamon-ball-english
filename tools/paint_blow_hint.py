"""Paint "Blow, blow" into pinball/effect/effect_foofoo.tex.

The mic hint is one 128x64 texture holding two frames: the line
ぶ～ぶ～して on the top half (ink y 3..28) and the small ね that follows it on
the bottom half (ink y 35..59).  The engine draws it over the gameplay screen;
the letters are white with a lavender #A5A5E7 halo and blue #4A84FF strokes
inside them.

The English keeps the layers in the same order - lavender outside, blue
inside that, white body - so the hint reads as the same white bobbly
lettering, and the two frames stay in their own halves of the texture.
The tiny ね frame - the "OK!" nudge at the end of the sentence - is gone: the
bottom half is now left as the transparent page colour, so the hint is just
"Blow, blow".  Nothing is drawn there.

    python tools/paint_blow_hint.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom

from ntex_codec import NTex
import lettering as L

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
BASE = 'pinball/effect/effect_foofoo'
OUT = os.path.join('translated images', 'story mode', 'screens', '11_blow_hint.png')

# (text, ink top, x, max width, max height)
FRAMES = [('Blow, blow', 3, None, 118, 26)]
FACE = 'CherryBombOne-Regular.ttf'
RIM = (165, 165, 231)         # palette: lavender halo
BODY = (74, 132, 255)         # palette: blue stroke
CORE = (255, 255, 255)        # palette: white body


def pick_size(text, max_w, max_h, lo=6, hi=40):
    """Largest size whose ink fits the box."""
    best = lo
    for size in range(lo, hi + 1):
        w, h = L.text_size(text, L.font(FACE, size))
        if w <= max_w and h <= max_h:
            best = size
    return best


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(rom.getFileByName(BASE + '.tex'), name=BASE + '.tex')
    img = tex.to_image().convert('RGB')

    wiped = L.wipe(img, (0, 0, img.width, img.height), L.PINK)
    for text, top, x, max_w, max_h in FRAMES:
        size = pick_size(text, max_w, max_h)
        sprite = L.layered_text(text, FACE, size, RIM, BODY,
                                [CORE] * len(text), L.PINK, rim_w=2, body_w=1)
        if x is None:
            x = (img.width - sprite.width) // 2
        img.paste(sprite, (x, top))
        print('  %-12r %2d px, ink %dx%d at (%d,%d)'
              % (text, size, sprite.width, sprite.height, x, top))
    L.snap(img, tex.palette)

    img.save(OUT)
    print('%-22s %d frame(s) repainted, %d retail px wiped'
          % (os.path.basename(OUT), len(FRAMES), wiped))
    return 0


if __name__ == '__main__':
    sys.exit(main())
