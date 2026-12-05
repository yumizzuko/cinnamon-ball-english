"""Restore the transparent margin of the six main-menu buttons (hm_01).

"translated images/04_buttons.png" was saved without an alpha channel, so the
pink page behind the button sheet was painted into it.  Through the palette
every one of those pixels lands on palette 4, a salmon one step off the matte
#F77384 - invisible on the plain pink page, but drawn as SALMON.  On the
bookmark screen the same sheet is composited over a white/polka background and
those pixels show up as a thin red line following the edge of every medallion
and ribbon.

The fix is the mask the retail texture already carries: wherever the retail
hm_01 uses palette index 0 (transparent) AND the edited picture is still the
matte colour (within DISTANCE of #F77384), the pixel is transparent again.
Art the artist actually grew into those places is a different colour, so it is
kept (78 pixels in the current picture, mostly the soft shadow under a ribbon).

    python tools/fix_buttons.py
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nds_repack import RomImage
from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
SRC = os.path.join(ROOT, 'translated images', '04_buttons.png')
OUT = os.path.join(ROOT, 'build', 'buttons_fixed')
MATTE = (247, 115, 132)     # palette index 0 of menu/hm_01.tex
DISTANCE = 60               # euclidean, in 0..255 per channel

os.makedirs(OUT, exist_ok=True)
rom = RomImage(ROM)
path = 'menu/hm_01.tex'
tex = NTex(rom.data(path), name=path)
img = Image.open(SRC).convert('RGB').load()
enc = tex.encode(Image.open(SRC))     # the edited picture through the retail palette
idx = bytearray(NTex(enc, name=path).indices)
restored = grown = 0
for y in range(tex.h):
    for x in range(tex.w):
        i = y * tex.w + x
        if tex.indices[i] != 0:
            continue
        c = img[x, y]
        d = sum((c[j] - MATTE[j]) ** 2 for j in range(3)) ** 0.5
        if d <= DISTANCE:
            if idx[i] != 0:
                restored += 1
            idx[i] = 0
        else:
            grown += 1
data = tex.header + tex.pal_raw + tex.pack_indices(idx)
out = NTex(data, name=path).to_image()
dst = os.path.join(OUT, '04_buttons.png')
out.save(dst)
print('hm_01: %d pixels back to transparent, %d kept as art -> %s' % (restored, grown, dst))
