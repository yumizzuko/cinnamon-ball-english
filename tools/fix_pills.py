"""Rebuild the three footer pills from their painted English letters.

The PNGs in "translated images/" for hm_go_o/hm_back_o/hm_select_o were saved
without an alpha channel and with the page background painted over the sprite,
so they carry neither the 2 px transparent margin nor the 1 px blue rim: run
straight through the palette they become a full-bleed block with grey/pink
speckle along the top and bottom rows.

The old version of this tool painted every bright pixel of the PNG as palette
index 4 (white). That kept the retail kana strokes too: they are bright enough
to pass the threshold, so the letters and the leftover kana melted into blobs.

This version works per pixel on the index layer of the retail texture:

    x < 12 (the (A)/(B)/(+) badge)   keep the retail index untouched
    retail index 0 (transparent)     keep 0 - the margin stays transparent
    retail index 1 (blue rim)        keep 1 - the rim stays 1 px wide
    anywhere else                    a bright pixel of the edited PNG (the
                                     new letter) becomes the palette's white,
                                     a dull one becomes palette 2, the flat
                                     face colour the retail word sits on

So the pill's own shape, rim and badge come from the retail art and only the
25x12 word area (x 12..37, y 4..11) is repainted from the PNG. Two colours,
no dithering: exactly the retail style, and no kana can survive the pass.

    python tools/fix_pills.py
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nds_repack import RomImage
from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
SRC = os.path.join(ROOT, 'translated images')
OUT = os.path.join(ROOT, 'build', 'pills_fixed')
BADGE_X = 12        # (A)/(B)/(+) badge occupies x 0..11
TRANSPARENT = 0
RIM = 1


FACE = 2            # flat colour the retail word sits on
BRIGHT = 200        # min(R,G,B) of the edited PNG at or above this = letter


def white_index(palette_rgb):
    """The palette's white entry (4 in two pills, 6 in the blue one)."""
    return min(range(len(palette_rgb)),
               key=lambda i: sum((palette_rgb[i][j] - 255) ** 2 for j in range(3)))


os.makedirs(OUT, exist_ok=True)
rom = RomImage(ROM)
for name in ('hm_go_o', 'hm_back_o', 'hm_select_o'):
    path = 'menu/%s.tex' % name
    tex = NTex(rom.data(path), name=path)
    pal = tex.palette
    img = Image.open(os.path.join(SRC, name + '.png')).convert('RGB').load()
    white = white_index(pal)
    idx = bytearray(tex.indices)
    painted = kept = 0
    for y in range(tex.h):
        for x in range(tex.w):
            i = y * tex.w + x
            if x < BADGE_X:
                kept += 1
                continue
            if tex.indices[i] in (TRANSPARENT, RIM):
                kept += 1
                continue
            idx[i] = white if min(img[x, y]) >= BRIGHT else FACE
            painted += 1
    data = tex.header + tex.pal_raw + tex.pack_indices(idx)
    out = NTex(data, name=path).to_image()
    out.save(os.path.join(OUT, name + '.png'))
    print('%s: %d word pixels repainted, %d kept from retail -> build/pills_fixed/%s.png'
          % (name, painted, kept, name))
