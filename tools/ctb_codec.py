"""CT01 cell banks (".ctb"): a tilemap over an NTEX tile atlas.

Some screens are not one texture drawn once. Their texture is an 8x8 tile atlas
and the picture shown is assembled by a companion cell bank:

    "CT01" | 12 more header bytes | map_w*map_h * u16   (tile numbers, row major)

Tile n of the atlas is at (8*(n % (tex.w//8)), 8*(n // (tex.w//8))). The picture
is map_w*8 x map_h*8 pixels, drawn at 1:1 with no scaling.

So the card on screen is a mosaic: a line of text is a row of tiles that sit
next to each other in the map but nowhere near each other in the atlas. Do not
edit the atlas by hand - edit the assembled picture and let apply() put the
tiles back. Tiles the map uses more than once (flat backgrounds) are handled by
giving an edited cell a spare tile and repointing that one map entry.
"""

import struct

from PIL import Image

MAGIC = b'CT01'
HEADER = 16
TILE = 8


class CellBank(object):
    def __init__(self, data, name='<ctb>'):
        self.name = name
        self.raw = bytes(data)
        if self.raw[:4] != MAGIC:
            raise ValueError('%s: not a CT01 cell bank' % name)
        self.map_w, self.map_h = struct.unpack_from('<2H', self.raw, 4)
        n = self.map_w * self.map_h
        if len(self.raw) != HEADER + 2 * n:
            raise ValueError('%s: %d bytes does not match its %dx%d map'
                             % (name, len(self.raw), self.map_w, self.map_h))
        self.map = list(struct.unpack_from('<%dH' % n, self.raw, HEADER))

    @property
    def size(self):
        """Size in pixels of the picture this bank describes."""
        return (self.map_w * TILE, self.map_h * TILE)

    def pack(self, mapping):
        """Bank bytes with a new tilemap; the header is copied verbatim."""
        return self.raw[:HEADER] + struct.pack('<%dH' % len(mapping), *mapping)


def _tiles(atlas, cols, rows):
    return [atlas.crop((i * TILE, j * TILE, i * TILE + TILE, j * TILE + TILE))
            for j in range(rows) for i in range(cols)]


def _xy(bank, cell):
    return ((cell % bank.map_w) * TILE, (cell // bank.map_w) * TILE)


def _atlas_tiles(tex, bank):
    atlas = tex.to_image().convert('RGB')
    tiles = _tiles(atlas, tex.w // TILE, tex.h // TILE)
    hi = max(bank.map)
    if hi >= len(tiles):
        raise ValueError('%s: tile %d is past the end of the %dx%d atlas'
                         % (bank.name, hi, tex.w, tex.h))
    return atlas, tiles


def assemble(tex, bank):
    """The picture this texture and bank draw, map_w*8 x map_h*8 at 1:1."""
    atlas, tiles = _atlas_tiles(tex, bank)
    out = Image.new('RGB', bank.size)
    for cell, k in enumerate(bank.map):
        out.paste(tiles[k], _xy(bank, cell))
    return out


def apply_from_scratch(tex, bank, img):
    """Write an edited picture back by rebuilding the atlas from it.

    apply() keeps the retail tile numbers and only moves cells whose tile is
    shared; that needs a spare tile for every changed shared cell.  A screen
    that is repainted as a whole (a banner whose lettering is replaced) has no
    spares, so this instead lays the picture out as fresh 8x8 tiles, gives
    identical blocks one tile each and rewrites the whole map.  Tiles the new
    picture does not use keep their retail art, so the atlas stays valid.

    Returns (tex_bytes, ctb_bytes, tile_count).
    """
    img = img.convert('RGB')
    if img.size != bank.size:
        raise ValueError('picture is %dx%d, this screen is %dx%d'
                         % (img.size[0], img.size[1], bank.size[0],
                            bank.size[1]))
    atlas = tex.to_image().convert('RGB')
    cols = tex.w // TILE
    rows = tex.h // TILE
    capacity = cols * rows

    tiles = []
    index = {}
    mapping = []
    for cell in range(bank.map_w * bank.map_h):
        x, y = _xy(bank, cell)
        block = img.crop((x, y, x + TILE, y + TILE))
        key = block.tobytes()
        k = index.get(key)
        if k is None:
            if len(tiles) >= capacity:
                raise ValueError('the picture needs more than the %d tiles in '
                                 'the %dx%d atlas' % (capacity, tex.w, tex.h))
            k = len(tiles)
            index[key] = k
            tiles.append(block)
        mapping.append(k)

    out = atlas.copy()
    for k, tile in enumerate(tiles):
        out.paste(tile, ((k % cols) * TILE, (k // cols) * TILE))
    return tex.encode(out), bank.pack(mapping), len(tiles)


def apply_grown(tex, bank, img):
    """Write a repainted screen back, growing the atlas if it has to.

    A screen that is repainted from scratch needs one tile per distinct 8x8
    block, and the retail atlas is usually too small for that: the artist
    reused tiles far more aggressively than a repaint does.  This lays the
    picture out as fresh tiles, gives identical blocks one tile each, and
    makes the atlas TALLER (same width, so existing tile numbers keep their
    meaning) until they all fit.  The unused tail of the atlas keeps its
    retail art.

    Returns (tex_bytes, ctb_bytes, tile_count, (width, height)).
    """
    img = img.convert('RGB')
    if img.size != bank.size:
        raise ValueError('picture is %dx%d, this screen is %dx%d'
                         % (img.size[0], img.size[1], bank.size[0],
                            bank.size[1]))
    tiles = []
    index = {}
    mapping = []
    for cell in range(bank.map_w * bank.map_h):
        x, y = _xy(bank, cell)
        block = img.crop((x, y, x + TILE, y + TILE))
        key = block.tobytes()
        k = index.get(key)
        if k is None:
            k = len(tiles)
            index[key] = k
            tiles.append(block)
        mapping.append(k)

    cols = tex.w // TILE
    rows = max((len(tiles) + cols - 1) // cols, tex.h // TILE)
    w, h = tex.w, rows * TILE
    atlas = Image.new('RGB', (w, h))
    atlas.paste(tex.to_image().convert('RGB'), (0, 0))
    for k, tile in enumerate(tiles):
        atlas.paste(tile, ((k % cols) * TILE, (k // cols) * TILE))
    return tex.encode_sized(atlas), bank.pack(mapping), len(tiles), (w, h)


def apply(tex, bank, img):
    """Write an edited picture back into the atlas.

    Returns (tex_bytes, ctb_bytes, moved).  Both byte strings are None when the
    picture is unchanged; ctb_bytes is None when the tilemap did not change.
    moved counts cells repointed to another atlas tile because their own tile
    is drawn in more than one place.  Colours the palette lacks snap to the
    nearest entry when the atlas is re-encoded.
    """
    img = img.convert('RGB')
    if img.size != bank.size:
        raise ValueError('picture is %dx%d, this screen is %dx%d'
                         % (img.size[0], img.size[1], bank.size[0], bank.size[1]))
    atlas, tiles = _atlas_tiles(tex, bank)

    uses = {}
    for k in bank.map:
        uses[k] = uses.get(k, 0) + 1
    spare = [k for k in range(len(tiles)) if k not in uses]
    # first tile holding each content, so repeated flat blocks (erased text on a
    # plain background) share one tile instead of eating the spare ones
    seen = {}
    for k, tile in enumerate(tiles):
        seen.setdefault(tile.tobytes(), k)

    mapping = list(bank.map)
    moved = 0
    for cell, k in enumerate(mapping):
        x, y = _xy(bank, cell)
        block = img.crop((x, y, x + TILE, y + TILE))
        if block.tobytes() == tiles[k].tobytes():
            continue
        if uses[k] == 1:
            tiles[k] = block
            seen[block.tobytes()] = k
            continue
        new = seen.get(block.tobytes())
        if new is None:
            if not spare:
                raise ValueError('cell %d at %dx%d needs a tile of its own, but '
                                 'all %d atlas tiles are in use'
                                 % (cell, x, y, len(tiles)))
            new = spare.pop(0)
            tiles[new] = block
            seen[block.tobytes()] = new
        mapping[cell] = new
        uses[k] -= 1
        moved += 1

    out = atlas.copy()
    cols = tex.w // TILE
    for k, tile in enumerate(tiles):
        out.paste(tile, ((k % cols) * TILE, (k // cols) * TILE))
    if out.tobytes() == atlas.tobytes():
        return None, None, 0
    ctb = bank.pack(mapping) if mapping != bank.map else None
    return tex.encode(out), ctb, moved
