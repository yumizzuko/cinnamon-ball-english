"""Shared helpers for the banner painters.

The DS has no font: every word on these screens is painted pixels, so a
translation is drawn with a desktop font and then squeezed onto the texture's
own palette.  The retail lettering on the pinball banners is built in layers
(an outline colour, a body colour and a third colour inside), one colour per
glyph.  This module builds that look from any TrueType face:

    * the text is drawn at 4x and shrunk back down, so the edges are smooth
      without the font's own hinting getting in the way;
    * each glyph is drawn on its own so it can carry its own colours;
    * the layers come from the glyph mask (dilate for the outline, erode for
      the inner colour), and every colour used is one of the texture's
      existing palette entries.

Nothing here reads or writes the ROM; the painters do that.
"""
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), 'fonts')

PINK = (247, 115, 132)      # palette entry 0: the transparent page colour
WHITE = (255, 255, 255)


def font(name, size):
    """A face from fonts/ ('ComicNeue-Regular.ttf', ...) at `size` pixels."""
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def text_size(text, face):
    """(width, height) of the ink `text` draws in `face`."""
    left, top, right, bottom = face.getbbox(text)
    return right - left, bottom - top


def _character_masks(text, face):
    """One L-mode mask per character, already placed along the line.

    Each mask covers the whole line, so the caller can paint one glyph's
    colours and keep the others; the pen starts at the same offset in every
    mask and moves by the character's advance.
    """
    left, top, right, bottom = face.getbbox(text)
    pad = 12
    margins = [left]
    pen = 0.0
    for ch in text:
        margins.append(pen)
        pen += face.getlength(ch)
    w = int(round(pen)) + 2 * pad + 16
    h = (bottom - top) + 2 * pad
    out = []
    for ch, pen in zip(text, margins[1:]):
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).text((pad + int(round(pen)) - left, pad - top),
                               ch, font=face, fill=255)
        out.append(m)
    return out, (w, h), pad


def _dilate(mask, radius):
    if radius <= 0:
        return mask
    return mask.filter(ImageFilter.MaxFilter(2 * radius + 1))


def _erode(mask, radius):
    if radius <= 0:
        return mask
    return mask.filter(ImageFilter.MinFilter(2 * radius + 1))


def layered_text(text, face_name, size, rim, body, cores, background,
                 rim_w=2, body_w=2, scale=4):
    """Draw `text` with an outline, a body ring and a per-glyph inner colour.

    rim       colour of the outermost outline (rim_w pixels)
    body      colour of the ring inside it
    cores     one colour (or None) per character, filling what is left
    background  colour around the letters (PINK, or the page they sit on)

    Returns the finished sprite, cropped to its ink.
    """
    masks, size4, pad = _character_masks(text, font(face_name, size * scale))
    canvas = Image.new('RGB', size4, background)
    for m, core in zip(masks, cores):
        canvas.paste(rim, (0, 0) + size4, _dilate(m, rim_w * scale))
        canvas.paste(body, (0, 0) + size4, m)
        if core is not None:
            canvas.paste(core, (0, 0) + size4, _erode(m, body_w * scale))
    small = canvas.resize((size4[0] // scale, size4[1] // scale),
                          Image.LANCZOS)
    box = ImageChops.difference(
        small, Image.new('RGB', small.size, background)).getbbox()
    return small.crop((max(0, box[0] - 1), max(0, box[1] - 1),
                       min(small.width, box[2] + 1),
                       min(small.height, box[3] + 1)))


def snap(img, palette):
    """Map every pixel onto the texture's own palette, as the encoder will."""
    cache = {}
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            col = px[x, y]
            if col not in cache:
                cache[col] = min(
                    palette,
                    key=lambda c: (2 * (c[0] - col[0]) ** 2 +
                                   4 * (c[1] - col[1]) ** 2 +
                                   (c[2] - col[2]) ** 2))
            px[x, y] = cache[col]
    return img


def wipe(img, box, colour):
    """Paint a rectangle back to a flat colour, clipped to the picture."""
    px = img.load()
    x0, y0, x1, y1 = box
    n = 0
    for y in range(max(0, y0), min(img.height, y1)):
        for x in range(max(0, x0), min(img.width, x1)):
            if px[x, y] != colour:
                px[x, y] = colour
                n += 1
    return n
