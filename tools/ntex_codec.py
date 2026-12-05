"""NTEX (Cinnamoroll - Cinnamon Ball) texture codec.

Format (32-byte header, little endian):
   0x00  char[4]  'NTEX'
   0x04  u32      pixel-data size in bytes
   0x08  u16      palette size in bytes (colors * 2)
   0x0A  u16      width
   0x0C  u16      height
   0x0E  u16      color count
   0x10  u16      unknown (1)
   0x12  u16      format: 0x0704 = 8bpp;  0x0703 = 4bpp (pixel order not stored here)
   0x14..0x1F     unknown (copied verbatim on encode)
   0x20  u16[]    BGR555 palette
   ...   u8[]     pixel / index data

Pixel layout is NOT recorded in the header: the same fmt 0x0703 stores both
8x8-tiled sprites and linear full-screen text pages. Known layout rules for
this game:
    * 8bpp (fmt 0x0704)                     -> 8x8 tiled
    * 4bpp whose name ends in _txt0          -> linear (story text pages)
    * every other 4bpp                      -> 8x8 tiled

The sa_si* plates used to be listed here as linear. They are 256x80 8x8-tiled
pictures (the sweets-album name plates); read as linear they are only noise.
Pass layout='tiled'/'linear' to override.

Usage:
    python3 ntex_dump.py in.tex out.png [--layout tiled|linear]
    python3 ntex_encode.py edited.png template.tex out.tex [--repalette]
"""
import os
import struct
import sys

from PIL import Image

HEADER_SIZE = 0x20


def guess_layout(name, bpp, fmt):
    """Layout for a texture, from its filename and depth."""
    base = name.rsplit('/', 1)[-1].lower()
    if base.endswith('.tex'):
        base = base[:-4]
    if bpp == 8:
        return 'tiled'
    if base.endswith('_txt0'):
        return 'linear'
    return 'tiled'


def _rgb555(c):
    r = (c & 0x1F)
    g = (c >> 5) & 0x1F
    b = (c >> 10) & 0x1F
    return ((r << 3) | (r >> 2), (g << 3) | (g >> 2), (b << 3) | (b >> 2))


def _to555(rgb):
    r, g, b = rgb[0] >> 3, rgb[1] >> 3, rgb[2] >> 3
    return (b << 10) | (g << 5) | r


class NTex(object):
    def __init__(self, path, layout=None, name=None):
        """`path` may be a filename or the raw file bytes."""
        if isinstance(path, (bytes, bytearray)):
            self.path = name or '<bytes>'
            data = bytes(path)
        else:
            self.path = path
            data = open(path, 'rb').read()
        if data[:4] != b'NTEX':
            raise ValueError('%s: not an NTEX file' % self.path)
        self.raw = data
        (self.data_size, self.pal_bytes, self.w, self.h,
         self.colors) = struct.unpack_from('<IHHHH', data, 4)
        self.fmt = struct.unpack_from('<H', data, 0x12)[0]
        self.header = data[:HEADER_SIZE]
        self.pal_off = HEADER_SIZE
        self.pix_off = HEADER_SIZE + self.pal_bytes
        self.pix_bytes = len(data) - self.pix_off
        self.bpp = 8 if self.pix_bytes >= self.w * self.h else 4
        self.layout = layout or guess_layout(self.path, self.bpp, self.fmt)
        self.tiled = self.layout == 'tiled'
        self.tile_bytes = 64 if self.bpp == 8 else 32

        self.pal_raw = data[self.pal_off:self.pix_off]
        self.palette = [_rgb555(struct.unpack_from('<H', self.pal_raw, i * 2)[0])
                        for i in range(self.pal_bytes // 2)]
        self.palette555 = [struct.unpack_from('<H', self.pal_raw, i * 2)[0]
                           for i in range(self.pal_bytes // 2)]
        self.indices = self._unpack_indices()

    # ---------------------------------------------------------------- decoding
    def _scan_offsets(self):
        """Yield (pixel_number, byte_offset, nibble_shift) in storage order."""
        h, w = self.h, self.w
        tw = w // 8
        if self.tiled and self.bpp == 8:
            for y in range(h):
                for x in range(w):
                    ti = (y // 8) * tw + (x // 8)
                    yield y * w + x, self.pix_off + ti * 64 + (y % 8) * 8 + (x % 8), 0
        elif self.tiled and self.bpp == 4:
            for y in range(h):
                for x in range(w):
                    ti = (y // 8) * tw + (x // 8)
                    yield (y * w + x,
                           self.pix_off + ti * 32 + (y % 8) * 4 + (x % 8) // 2,
                           0 if x % 2 == 0 else 4)
        elif self.bpp == 4:
            row = w // 2
            for y in range(h):
                for x in range(w):
                    yield (y * w + x,
                           self.pix_off + y * row + x // 2,
                           0 if x % 2 == 0 else 4)
        else:
            for y in range(h):
                for x in range(w):
                    yield y * w + x, self.pix_off + y * w + x, 0

    def _unpack_indices(self):
        data = self.raw
        mask = 0xFF if self.bpp == 8 else 0xF
        out = bytearray(self.w * self.h)
        for px, off, shift in self._scan_offsets():
            out[px] = (data[off] >> shift) & mask
        return out

    def to_image(self):
        w, h = self.w, self.h
        pal = self.palette
        px = [pal[i] if i < len(pal) else (255, 0, 255) for i in self.indices]
        img = Image.new('RGB', (w, h))
        img.putdata(px)
        return img

    # ---------------------------------------------------------------- encoding
    def encode_sized(self, img):
        """Full .tex bytes for `img` at any size, keeping this palette.

        Used when a tile atlas has to grow: the header's width, height and
        pixel-data size are rewritten, the palette bytes are kept exactly and
        the picture is stored in this texture's own 8x8-tiled layout.  4bpp
        textures are not resized.
        """
        if self.bpp != 8:
            raise ValueError('%s: only 8bpp textures can be resized'
                             % self.path)
        w, h = img.size
        if w % 8 or h % 8:
            raise ValueError('atlas size must be a multiple of 8, got %dx%d'
                             % (w, h))
        lookup = {}
        for i, c in enumerate(self.palette):
            lookup.setdefault(c, i)
        cache = {}
        raw = img.convert('RGB').tobytes()
        idx = bytearray(w * h)
        for n in range(w * h):
            c = (raw[3 * n], raw[3 * n + 1], raw[3 * n + 2])
            j = cache.get(c)
            if j is None:
                j = lookup.get(c)
                if j is None:
                    j = min(range(len(self.palette)),
                            key=lambda k: (2 * (self.palette[k][0] - c[0]) ** 2 +
                                           4 * (self.palette[k][1] - c[1]) ** 2 +
                                           (self.palette[k][2] - c[2]) ** 2))
                cache[c] = j
            idx[n] = j
        out = bytearray(w * h)
        o = 0
        for ty in range(h // 8):
            for tx in range(w // 8):
                for y in range(8):
                    base = (ty * 8 + y) * w + tx * 8
                    out[o:o + 8] = idx[base:base + 8]
                    o += 8
        header = bytearray(self.header)
        struct.pack_into('<I', header, 0x04, w * h)
        struct.pack_into('<H', header, 0x0A, w)
        struct.pack_into('<H', header, 0x0C, h)
        return bytes(header) + self.pal_raw + bytes(out)

    def pack_indices(self, indices):
        """Store a w*h index array using this texture's layout."""
        out = bytearray(self.pix_bytes)
        mask = 0xFF if self.bpp == 8 else 0xF
        for px, off, shift in self._scan_offsets():
            rel = off - self.pix_off
            out[rel] |= (indices[px] & mask) << shift
        return bytes(out)

    def encode(self, img, repalette=False, dither=False, preserve_indices=True):
        """Return full .tex bytes for `img`.

        repalette=False : keep the original palette bytes exactly and map the
                          image's colours onto it (exact match, else nearest).
        repalette=True  : rebuild the palette (same number of slots) from the
                          image, so colours can be changed freely.
        preserve_indices: when a pixel still carries the colour the original
                          texture used at that position, keep its original
                          index. Needed because palettes can hold duplicate
                          colours (otherwise the byte output is still visually
                          identical, just remapped to the first duplicate).
        """
        if img.size != (self.w, self.h):
            raise ValueError('%s: image is %dx%d but texture needs %dx%d'
                             % (self.path, img.size[0], img.size[1], self.w, self.h))
        if img.mode != 'RGB':
            img = img.convert('RGB')

        ncol = self.pal_bytes // 2
        if repalette:
            counts = img.getcolors(maxcolors=img.size[0] * img.size[1]) or []
            counts.sort(key=lambda c: (-c[0], c[1]))
            unique = [c for _n, c in counts]
            if len(unique) <= ncol:
                # lossless: every colour the drawing uses gets its own slot
                palette_rgb = unique + [(0, 0, 0)] * (ncol - len(unique))
                lookup = {c: i for i, c in enumerate(unique)}
                indices = [lookup[c] for c in img.getdata()]
            else:
                q = img.quantize(colors=ncol, method=Image.MEDIANCUT, dither=dither)
                qpal = q.getpalette()[:ncol * 3]
                palette_rgb = [tuple(qpal[i * 3:i * 3 + 3]) for i in range(ncol)]
                indices = list(q.getdata())
            pal_raw = b''.join(struct.pack('<H', _to555(c)) for c in palette_rgb)
            self.palette = palette_rgb
            self.palette555 = [struct.unpack('<H', pal_raw[i * 2:i * 2 + 2])[0]
                               for i in range(ncol)]
            self.pal_raw = pal_raw
        else:
            palette_rgb = self.palette
            lookup = {}
            for i, c in enumerate(palette_rgb):
                lookup.setdefault(c, i)
            orig = self.indices if preserve_indices else None
            indices = bytearray(self.w * self.h)
            cache = {}
            for i, c in enumerate(img.getdata()):
                if orig is not None and palette_rgb[orig[i]] == c:
                    indices[i] = orig[i]
                    continue
                idx = cache.get(c)
                if idx is None:
                    idx = lookup.get(c)
                    if idx is None:
                        idx = min(range(len(palette_rgb)),
                                  key=lambda j: ((palette_rgb[j][0] - c[0]) ** 2 * 2 +
                                                 (palette_rgb[j][1] - c[1]) ** 2 * 4 +
                                                 (palette_rgb[j][2] - c[2]) ** 2))
                    cache[c] = idx
                indices[i] = idx
        return self.header + self.pal_raw + self.pack_indices(indices)


def decode_file(path):
    return NTex(path).to_image()


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    src, dst = argv[1], argv[2]
    NTex(src).to_image().save(dst)
    print('decoded %s -> %s' % (src, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
