# STATUS: audit tool, not a build step - screens still retail
"""Sweep the whole retail ROM for screens that are still untouched.

For every .tex, render it the way the game does (assembled through its cell
bank when it has one), render the same file from the English build, and keep
the ones whose pixels are identical: those were never edited.  Writes contact
sheets, 48 per sheet, with the file name above each thumbnail.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image, ImageDraw

from ctb_codec import CellBank, assemble
from ntex_codec import NTex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JP = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
EN = os.path.join(ROOT, 'cinnamon_ball_english.nds')
OUT = os.path.join(ROOT, 'build', 'audit')


def render(rom, name, paths):
    tp = name[:-4]
    tex = NTex(bytes(rom.getFileByName(name)), name=tp)
    if tp + '.ctb' in paths:
        return assemble(tex, CellBank(bytes(rom.getFileByName(tp + '.ctb')), name=tp)).convert('RGB')
    return tex.to_image().convert('RGB')


def main():
    jp = ndspy.rom.NintendoDSRom.fromFile(JP)
    en = ndspy.rom.NintendoDSRom.fromFile(EN)
    jpaths = set(jp.filenames.filenameOf(i) for i in range(len(jp.files)))
    epaths = set(en.filenames.filenameOf(i) for i in range(len(en.files)))
    tex = sorted(p for p in jpaths if p and p.lower().endswith('.tex'))
    print('%d textures' % len(tex))
    untouched, missing = [], []
    for p in tex:
        if p not in epaths:
            missing.append(p)
            continue
        try:
            a = render(jp, p, jpaths)
            b = render(en, p, epaths)
        except Exception as e:
            missing.append(p + '  (%s)' % e)
            continue
        if a.tobytes() == b.tobytes():
            untouched.append((p, a))
    print('untouched: %d' % len(untouched))
    print('unreadable/missing: %d' % len(missing))
    for m in missing:
        print('  ', m)

    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    TW, TH, COLS, ROWS = 128, 96, 8, 6
    per = COLS * ROWS
    for s in range(0, len(untouched), per):
        chunk = untouched[s:s + per]
        sheet = Image.new('RGB', (COLS * (TW + 2), ROWS * (TH + 12)), (24, 24, 24))
        d = ImageDraw.Draw(sheet)
        for i, (p, img) in enumerate(chunk):
            x = (i % COLS) * (TW + 2)
            y = (i // COLS) * (TH + 12)
            d.text((x + 1, y), p.split('/')[-1][:24], fill=(255, 255, 255))
            th = img.copy()
            th.thumbnail((TW, TH), Image.NEAREST)
            sheet.paste(th, (x + 1, y + 10))
        dst = os.path.join(OUT, 'untouched_%02d.png' % (s // per))
        sheet.save(dst)
        print('sheet', dst)
    with open(os.path.join(OUT, 'untouched.txt'), 'w', encoding='utf-8') as fh:
        for p, _ in untouched:
            fh.write(p + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
