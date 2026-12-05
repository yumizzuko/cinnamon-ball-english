"""Paint menu/re_highscore_o.tex - the "HIGH SCORE!" word art.

The retail texture is a 64x32 4bpp graphic: the katakana ハイスコア！ in white,
rimmed in orange (#FF7B21), slanted about 20 degrees up to the right, sitting
on the page pink (#F77384).  The game blits it over the results screen beside
the blue high-score number, so it has to stay exactly 64x32 - nothing can grow.

The English is the same words in the build's logo face: Cherry Bomb One (the
font already used for the stage-select names and the banners), white fill with
a 1 px orange rim, same slant.  The lettering is supersampled 4x, rotated and
downscaled, so the edges carry the same anti-aliasing shades the retail art
has; the palette is untouched and every pixel is snapped onto one of its own
16 colours.

    python tools/paint_highscore.py      # writes build/words/re_highscore.png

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
SOURCE = 'menu/re_highscore_o.tex'
OUT = os.path.join(ROOT, 'build', 'words', 're_highscore.png')
FONT = os.path.join(ROOT, 'fonts', 'CherryBombOne-Regular.ttf')

TEXT = 'HI-SCORE!'
SLANT = -20            # degrees, the retail lean
SS = 4                 # supersample factor
ORANGE = (255, 123, 33)
WHITE = (255, 255, 255)
BG = (247, 115, 132)
LIMIT = (62, 30)       # the word must fit inside the canvas with 1 px of air


def dilate(mask, radius):
    """The mask grown by `radius` px (square kernel) - the orange rim."""
    out = mask
    for _ in range(radius):
        w, h = out.size
        grown = out.copy()
        src, dst = out.load(), grown.load()
        for y in range(h):
            for x in range(w):
                if src[x, y]:
                    continue
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and src[nx, ny]:
                            dst[x, y] = 255
                            break
                    else:
                        continue
                    break
        out = grown
    return out


def layer_for(size):
    """The word as an RGBA layer at 4x, rotated, ready to be shrunk."""
    font = ImageFont.truetype(FONT, size * SS)
    left, top, right, bottom = font.getbbox(TEXT)
    w, h = right - left, bottom - top
    pad = 3 * SS
    fill = Image.new('L', (w + 2 * pad, h + 2 * pad), 0)
    ImageDraw.Draw(fill).text((pad - left, pad - top), TEXT, font=font, fill=255)
    rim = dilate(fill, SS)

    layer = Image.new('RGBA', fill.size, (0, 0, 0, 0))
    layer.paste(Image.new('RGBA', fill.size, ORANGE + (255,)), (0, 0), rim)
    layer.paste(Image.new('RGBA', fill.size, WHITE + (255,)), (0, 0), fill)
    return layer.rotate(SLANT, resample=Image.BICUBIC, expand=True)


def paint(base):
    """Draw the word onto `base` (a cleared 64x32 RGB picture)."""
    for size in range(16, 6, -1):
        layer = layer_for(size)
        small = layer.resize(
            (max(1, layer.width // SS), max(1, layer.height // SS)),
            Image.LANCZOS)
        if small.width <= LIMIT[0] and small.height <= LIMIT[1]:
            break
    else:
        raise SystemExit('cannot fit %r' % TEXT)

    ox = (base.width - small.width) // 2
    oy = (base.height - small.height) // 2
    over = Image.new('RGBA', base.size, (0, 0, 0, 0))
    over.paste(small, (ox, oy))
    out = Image.alpha_composite(base.convert('RGBA'), over).convert('RGB')
    return out, size, small.size, (ox, oy)


def snap(img, palette):
    """Every pixel onto the texture's own palette; exact background kept."""
    cols = [c for c in palette if c != (0, 0, 0)]
    cache = {}
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            c = px[x, y]
            if c == BG:
                continue
            best = cache.get(c)
            if best is None:
                best = min(cols, key=lambda p: (p[0] - c[0]) ** 2
                           + (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2)
                cache[c] = best
            px[x, y] = best


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    tex = NTex(bytes(rom.getFileByName(SOURCE)), name=SOURCE)
    img = tex.to_image().convert('RGB')
    if img.size != (64, 32):
        raise SystemExit('%s decoded to %dx%d, expected 64x32'
                         % (SOURCE, img.width, img.height))

    wiped = 0
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y] != BG:
                px[x, y] = BG
                wiped += 1

    out, size, dim, pos = paint(img)
    snap(out, tex.palette)

    out_dir = os.path.dirname(OUT)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    out.save(OUT)
    print('%s: %d retail px wiped, %r at %d px, %dx%d at %d,%d'
          % (os.path.basename(OUT), wiped, TEXT, size, dim[0], dim[1],
             pos[0], pos[1]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
