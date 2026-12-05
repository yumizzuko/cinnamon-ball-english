"""Translate the five story screens that repainting whole is too big for.

ev_tutorial, ev_st0001rule, ev_st0001start, ev_scoremenu and ev_nurieunlock are
128-wide tile atlases with almost no spare tiles (325 of 336, 246 of 256, 310 of
320, 60 of 64, 62 of 64).  Repainting one from scratch needs two to three times
the atlas, which is why these five went back to Japanese.

This script does the other thing: it starts from the RETAIL picture, wipes only
the little boxes the kana sits in, and draws the English there.  The boxes are
plain card white (or the title's yellow, or the banner's pink), so erasing them
costs nothing, and the new letters land in the same 8x8 blocks the kana used.
The result still fits the retail atlas, so it goes through --set-tiles and no
texture grows.

    python tools/paint_story_cards.py
    # build/story_cards/*.png are then passed with --set-tiles.

Wording follows the finished cards the translator wrote (translated images/
story mode/screens/01, 02, 03, 07, 08), shortened only where a box is narrow.
Letters are Comic Neue Bold, drawn at 4x and thresholded down, so they stay
1-bit like the retail art; only colours the texture already has are used.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from ntex_codec import NTex
from ctb_codec import CellBank, assemble
import pill_label

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'story_cards')
FONT = os.path.join(ROOT, 'fonts', 'ComicNeue-Bold.ttf')

WHITE = (255, 255, 255)
CARD = (247, 255, 247)      # the score / unlock cards' own white
YELLOW = (255, 255, 123)    # the tutorial title's ellipse
PINK = (247, 115, 132)      # the page behind every one of these screens
BLUE = (99, 156, 198)       # kana ink on the tutorial and rule cards
INK = (74, 132, 255)        # the darker blue of the banner letters
ORANGE = (247, 189, 123)    # the score heading
PILL = (247, 140, 156)      # the (A) pill's own pink on these two cards

# A block is (box, text, ink, size, align, style, background)
#   box   x0, y0, x1, y1 - the area wiped and filled (inclusive)
#   style 'plain'   - just the ink
#         'outline' - a 1 px ink rim around a white body
SCREENS = {
    'pinball/event/ev_tutorial': [
        ((74, 7, 184, 32), 'How to play', BLUE, 13, 'center', 'span', YELLOW),
        ((20, 36, 85, 87),
         'Fell in the left hole? Blow into the mic to lift him up!',
         BLUE, 9, 'center', 'plain', WHITE),
        ((20, 95, 85, 148), 'Press L or the D-PAD to trigger the left flipper',
         BLUE, 9, 'center', 'plain', WHITE),
        ((174, 95, 235, 148), 'Press R or A/B/X/Y to trigger the right flipper',
         BLUE, 9, 'center', 'plain', WHITE),
        # the (A) pill's word; the badge and the pill itself are retail art
        ((0, 0, 0, 0), 'NEXT', WHITE, 12, 'center', 'pill', PILL),
    ],
    'pinball/event/ev_st0001rule': [
        ((22, 28, 84, 46), 'Aim for', BLUE, 10, 'right', 'plain', WHITE),
        ((136, 28, 234, 46), 'the stars!', BLUE, 10, 'left', 'plain', WHITE),
        ((22, 60, 80, 80), 'Grab the', BLUE, 10, 'right', 'plain', WHITE),
        ((76, 86, 200, 104), 'when they appear!', BLUE, 10, 'center', 'plain', WHITE),
        ((36, 110, 86, 130), 'Get the', BLUE, 10, 'right', 'plain', WHITE),
        ((112, 110, 214, 130), 'to clear the stage!', BLUE, 10, 'left', 'plain', WHITE),
        ((88, 138, 170, 158), '', BLUE, 10, 'center', 'plain', WHITE),
        ((0, 0, 0, 0), 'NEXT', WHITE, 12, 'center', 'pill', PILL),
    ],
    'pinball/event/ev_st0001start': [
        ((4, 0, 188, 25), 'STAGE 1 - THE RANCH', INK, 16, 'center', 'outline', PINK),
        ((108, 94, 252, 127), 'START!', INK, 26, 'center', 'outline', PINK),
    ],
    'pinball/event/ev_scoremenu': [
        ((28, 32, 82, 47), 'SCORE', ORANGE, 11, 'left', 'plain', CARD),
    ],
    'pinball/event/ev_nurieunlock': [
        ((54, 28, 194, 60), 'You have unlocked a new coloring page!',
         INK, 11, 'center', 'plain', CARD),
    ],
}


def mask_of(text, size, max_w, max_h, align):
    """The text as a 1-bit mask at the largest size that fits the box.

    Rendered at the size it is drawn at - the DS art is 1-bit, and a
    downscaled render loses the thin strokes and reads as mush at these
    sizes.  The lines are word-wrapped to the box width first.
    """
    for cur in range(size, 5, -1):
        font = ImageFont.truetype(FONT, cur)
        lines = wrap(text, font, max_w)
        lh = cur + 2
        w = int(max(font.getlength(t) for t in lines) + 0.999)
        h = lh * (len(lines) - 1) + cur
        if w > max_w or h > max_h:
            continue
        img = Image.new('L', (w + 2, lh * len(lines) + 2), 0)
        d = ImageDraw.Draw(img)
        for i, t in enumerate(lines):
            d.text((1, 1 + i * lh), t, font=font, fill=255)
        out = img.point(lambda v: 255 if v >= 100 else 0)
        box = out.getbbox()
        return out.crop(box), cur
    raise SystemExit('cannot fit %r' % text)


def wrap(text, font, max_w):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rim(mask, px=1):
    """The mask grown by `px` pixels: an ink rim around the letters."""
    img = mask
    for _ in range(px):
        w, h = img.size
        out = img.copy()
        src, dst = img.load(), out.load()
        for y in range(h):
            for x in range(w):
                if src[x, y]:
                    continue
                for dy in range(-1, 2):
                    for dx in range(-1, 2):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and src[nx, ny]:
                            dst[x, y] = 255
                            break
                    else:
                        continue
                    break
        img = out
    return img


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    ok = True
    for tex_path, blocks in SCREENS.items():
        i = rom.filenames.idOf(tex_path + '.tex')
        j = rom.filenames.idOf(tex_path + '.ctb')
        tex = NTex(bytes(rom.files[i]), name=tex_path)
        bank = CellBank(bytes(rom.files[j]), name=tex_path)
        img = assemble(tex, bank).convert('RGB')
        cap = (tex.w // 8) * (tex.h // 8)
        for box, text, ink, size, align, style, bg in blocks:
            x0, y0, x1, y1 = box
            if style == 'span':
                # the title sits in a yellow ellipse, so wipe only the inside:
                # for each row, fill from the first to the last pixel of the
                # ellipse's own fill colour, which leaves its border alone
                pxx = img.load()
                for y in range(y0, y1 + 1):
                    cols = [x for x in range(x0, x1 + 1)
                            if pxx[x, y] == bg or pxx[x, y] == ink
                            or sum(abs(u - v) for u, v in
                                   zip(pxx[x, y], ink)) < 60]
                    if cols:
                        ImageDraw.Draw(img).line([(min(cols), y), (max(cols), y)],
                                                 fill=bg)
            elif style == 'pill':
                size_used, wbox, at = pill_label.paint(img, text, size)
                print('  %-14s pill %r %d px in x %d..%d y %d..%d at %d,%d'
                      % (tex_path.rsplit('/', 1)[-1], text, size_used,
                         wbox[0], wbox[2], wbox[1], wbox[3], at[0], at[1]))
                continue
            else:
                if bg == PILL:
                    # never paint over the pill's own rim: a box one pixel too
                    # wide turns the rounded end into a flat pink tag
                    pxx = img.load()
                    bad = [(x, y) for y in range(y0, y1 + 1)
                           for x in range(x0, x1 + 1) if pxx[x, y] == BLUE]
                    if bad:
                        raise SystemExit(
                            '%s: the %r box would paint over the pill rim at %r'
                            % (tex_path, text, bad[0]))
                ImageDraw.Draw(img).rectangle((x0, y0, x1, y1), fill=bg)
            if style == 'span':
                # the kana's edge pixels that fell on the white page beside
                # the ellipse go white again
                pxx = img.load()
                for y in range(y0, y1 + 1):
                    for x in range(x0, x1 + 1):
                        if pxx[x, y] in ((173, 198, 222), (181, 206, 231)):
                            pxx[x, y] = WHITE
            if not text:
                continue
            m, size = mask_of(text, size, x1 - x0 + 1, y1 - y0 + 1, align)
            w, h = m.size
            ox = x0 + (x1 - x0 + 1 - w) // 2 if align == 'center' else \
                 (x1 - w + 1) if align == 'right' else x0
            oy = y0 + (y1 - y0 + 1 - h) // 2
            ox = max(x0, min(ox, x1 - w + 1))
            if style == 'outline':
                for mask, fill in ((rim(m, 1), ink), (m, WHITE)):
                    st = Image.new('L', img.size, 0)
                    st.paste(mask, (ox, oy))
                    img.paste(fill, (0, 0) + img.size, st)
            else:
                st = Image.new('L', img.size, 0)
                st.paste(m, (ox, oy))
                img.paste(ink, (0, 0) + img.size, st)
            print('  %-14s size %2d  %dx%d at x %3d y %3d  %r'
                  % (os.path.basename(tex_path), size, w, h, ox, oy,
                     text if len(text) < 30 else text[:27] + '...'))
        seen = set()
        for ty in range(img.height // 8):
            for tx in range(img.width // 8):
                seen.add(img.crop((tx * 8, ty * 8, tx * 8 + 8,
                                   ty * 8 + 8)).tobytes())
        dst = os.path.join(OUT, os.path.basename(tex_path) + '.png')
        img.save(dst)
        flag = 'ok' if len(seen) <= cap else 'OVER BUDGET'
        ok = ok and len(seen) <= cap
        print('%-14s %d tiles of %d  %s' % (os.path.basename(tex_path),
                                            len(seen), cap, flag))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
