"""Paint menu/nu_obj.tex - the colouring screen's pressed pills.

The colouring screen draws its resting pills (CLEAR / BACK) from
menu/nu_01.tex, which the build already translates.  Pressing either pill
flashes a second, orange pair for a few frames; those live here, on the 64x128
8bpp object strip that also carries the pencil and marker icons:

    rows 32..63   the (B) badge followed by the katakana for BACK
    rows 66..86   the katakana for CLEAR

Both words sit white on the strip's flat orange face #EFAD18.  They are wiped
back to that face and redrawn white in Comic Neue Bold, the badge and the rest
of the strip untouched, so the strip keeps its size and its byte length.

    python tools/paint_nu_obj.py     # writes build/words/nu_obj.png

Rebuild with its --set line in BUILD.txt.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image

from ntex_codec import NTex
from paint_coming_soon import fit_mask

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
SOURCE = 'menu/nu_obj.tex'
OUT = os.path.join(ROOT, 'build', 'words', 'nu_obj.png')

FACE = (239, 173, 24)        # the pill's flat orange
WHITE = (255, 255, 255)

# (text, wipe box, text box) - wipe box holds only the katakana and its tint
JOBS = [
    ('BACK',  (18, 42, 43, 54), (18, 42, 43, 54)),   # after the (B) badge
    ('CLEAR', (6, 70, 42, 82), (6, 70, 42, 82)),
]
SIZE = 12            # Comic Neue Bold points; squeezed sideways if needed


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    retail = bytes(rom.getFileByName(SOURCE))
    tex = NTex(retail, layout='linear', name=SOURCE)
    img = tex.to_image().convert('RGB')
    if img.size != (64, 128):
        raise SystemExit('%s decoded to %dx%d, expected 64x128'
                         % (SOURCE, img.width, img.height))
    px = img.load()

    report = []
    for text, (wx0, wy0, wx1, wy1), (tx0, ty0, tx1, ty1) in JOBS:
        wiped = 0
        for y in range(wy0, wy1 + 1):
            for x in range(wx0, wx1 + 1):
                if px[x, y] != FACE:
                    px[x, y] = FACE
                    wiped += 1
        max_w, max_h = tx1 - tx0 + 1, ty1 - ty0 + 1
        mask, size = fit_mask(text, SIZE, max_w, max_h)
        ox = tx0 + (tx1 - tx0 + 1 - mask.width) // 2
        oy = ty0 + (ty1 - ty0 + 1 - mask.height) // 2
        st = Image.new('L', img.size, 0)
        st.paste(mask, (ox, oy))
        img.paste(WHITE, (0, 0) + img.size, st)
        report.append((text, size, mask.width, mask.height, ox, oy, wiped))

    out_dir = os.path.dirname(OUT)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    img.save(OUT)

    for text, size, w, h, ox, oy, wiped in report:
        print('%-6s %2d px, %dx%d at %d,%d (%d retail px wiped)'
              % (text, size, w, h, ox, oy, wiped))

    encoded = tex.encode(img)
    if len(encoded) != len(retail):
        raise SystemExit('encoded %d bytes, retail is %d'
                         % (len(encoded), len(retail)))
    print('%s: %d bytes, unchanged length, %d colours in palette'
          % (os.path.basename(OUT), len(encoded), tex.pal_bytes // 2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
