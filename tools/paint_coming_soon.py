"""Paint menu/nm_thumb99.tex - the "coming soon" card of the colouring menu.

The colouring menu (menu/nm_01.tex holds the empty card frames) draws one
thumbnail per page from menu/nm_thumb00..09, and nm_thumb99 is the placeholder
for the ones that are not in the demo: a Cinnamoroll doodle under the line
おたのしみに! ("look forward to it!").

That line is the only text on the 256x96 sheet.  It is repainted here in the
face this build uses for body lettering, Comic Neue Bold, in the texture's own
ink #639CC6, on one line centred where the kana sat (ink band y 15..25, inside
the card's white area x 21..103), so the doodle and the card border never move.

    python tools/paint_coming_soon.py    # writes build/words/nm_thumb99.png

Rebuild with the --set line in BUILD.txt.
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
SOURCE = 'menu/nm_thumb99.tex'
OUT = os.path.join(ROOT, 'build', 'words', 'nm_thumb99.png')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')

TEXT = 'COMING SOON!'
INK = (99, 156, 198)
WHITE = (255, 255, 255)
BOX = (21, 14, 103, 26)       # the kana's band, inside the card's white page


def fit_mask(text, size, max_w, max_h):
    for cur in range(size, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        left, top, right, bottom = font.getbbox(text)
        w, h = right - left, bottom - top
        if w <= max_w and h <= max_h:
            img = Image.new('L', (w + 2, h + 2), 0)
            ImageDraw.Draw(img).text((1 - left, 1 - top), text,
                                     font=font, fill=255)
            out = img.point(lambda v: 255 if v >= 100 else 0)
            return out.crop(out.getbbox()), cur
    raise SystemExit('cannot fit %r' % text)


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(bytes(rom.getFileByName(SOURCE)), name=SOURCE)
    img = tex.to_image().convert('RGB')
    if img.size != (256, 96):
        raise SystemExit('%s decoded to %dx%d, expected 256x96'
                         % (SOURCE, img.width, img.height))

    x0, y0, x1, y1 = BOX
    px = img.load()
    wiped = 0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[x, y] != WHITE:
                px[x, y] = WHITE
                wiped += 1

    mask, size = fit_mask(TEXT, 14, x1 - x0 + 1, y1 - y0 + 1)
    ox = x0 + (x1 - x0 + 1 - mask.width) // 2
    oy = y0 + (y1 - y0 + 1 - mask.height) // 2
    st = Image.new('L', img.size, 0)
    st.paste(mask, (ox, oy))
    img.paste(INK, (0, 0) + img.size, st)

    # snap every painted pixel onto the texture's own palette
    cols = [c for c in tex.palette if c != (0, 0, 0)]
    cache = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = px[x, y]
            if c in (WHITE, INK):
                continue
            best = cache.get(c)
            if best is None:
                best = min(cols, key=lambda p: sum((p[i] - c[i]) ** 2
                                                   for i in range(3)))
                cache[c] = best
            px[x, y] = best

    out_dir = os.path.dirname(OUT)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    img.save(OUT)
    print('%s: %d retail px wiped, %r at %d px, %dx%d at %d,%d'
          % (os.path.basename(OUT), wiped, TEXT, size, mask.width,
             mask.height, ox, oy))
    return 0


if __name__ == '__main__':
    sys.exit(main())
