"""The last two pieces of in-game Japanese.

  menu/st_oshimai          おしまい  -> THE END   (8bpp, linear, --set-linear)
  pinball/score/popupscore コンプ    -> COMP!     (the popup's completion tag)

    python tools/paint_last_text.py   -> build/words/{st_oshimai,popupscore}.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw, ImageFont

from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'words')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')


def fit(text, max_w, max_h, start):
    for cur in range(start, 4, -1):
        font = ImageFont.truetype(FONT, cur)
        bb = font.getbbox(text)
        if bb[2] - bb[0] <= max_w and bb[3] - bb[1] <= max_h:
            return font
    raise SystemExit('%r does not fit %dx%d' % (text, max_w, max_h))


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    os.makedirs(OUT, exist_ok=True)

    # 1. おしまい -------------------------------------------------------
    tp = 'menu/st_oshimai'
    tex = NTex(bytes(rom.getFileByName(tp + '.tex')), layout='linear', name=tp)
    img = tex.to_image().convert('RGB')
    ImageDraw.Draw(img).rectangle((58, 78, 200, 114), fill=(255, 255, 255))
    font = fit('THE END', 130, 26, 26)
    ImageDraw.Draw(img).text((128, 96), 'THE END', font=font,
                             fill=(140, 173, 255), anchor='mm')
    img.save(os.path.join(OUT, 'st_oshimai.png'))
    print('st_oshimai   THE END %d px' % font.size)

    # 2. コンプ ---------------------------------------------------------
    tp = 'pinball/score/popupscore'
    tex = NTex(bytes(rom.getFileByName(tp + '.tex')), name=tp)
    img = tex.to_image().convert('RGB')
    ImageDraw.Draw(img).rectangle((24, 17, 62, 31), fill=(247, 115, 132))
    font = fit('COMP!', 34, 12, 12)
    ImageDraw.Draw(img).text((41, 24), 'COMP!', font=font,
                             fill=(74, 132, 255), anchor='mm',
                             stroke_width=1, stroke_fill=(255, 255, 255))
    img.save(os.path.join(OUT, 'popupscore.png'))
    print('popupscore   COMP! %d px' % font.size)
    return 0


if __name__ == '__main__':
    sys.exit(main())
