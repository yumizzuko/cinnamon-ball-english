# STATUS: audit tool, not a build step - render texture sheets
"""Render a named list of retail textures into labelled contact sheets."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw

from ctb_codec import CellBank, assemble
from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - '
                         'Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'audit')


def main(paths, tag, scale=2, cols=3):
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    known = set(rom.filenames.filenameOf(i) for i in range(len(rom.files)))
    rendered = []
    for p in paths:
        p = p if p.endswith('.tex') else p + '.tex'
        if p not in known:
            print('missing', p)
            continue
        tp = p[:-4]
        tex = NTex(bytes(rom.getFileByName(p)), name=tp)
        if tp + '.ctb' in known:
            img = assemble(tex, CellBank(bytes(rom.getFileByName(tp + '.ctb')), name=tp))
        else:
            img = tex.to_image()
        rendered.append((p, img.convert('RGB')))
    if not rendered:
        return
    cw = max(i.width for _, i in rendered) * scale
    ch = max(i.height for _, i in rendered) * scale
    rows = (len(rendered) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (cw + 4), rows * (ch + 14)), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for i, (p, img) in enumerate(rendered):
        x = (i % cols) * (cw + 4)
        y = (i // cols) * (ch + 14)
        d.text((x + 2, y + 1), '%s  %dx%d' % (p, img.width, img.height),
               fill=(255, 255, 255))
        sheet.paste(img.resize((img.width * scale, img.height * scale), Image.NEAREST),
                    (x + 2, y + 12))
    dst = os.path.join(OUT, 'sel_%s.png' % tag)
    sheet.save(dst)
    print(dst)


if __name__ == '__main__':
    main(sys.argv[2:], sys.argv[1])
