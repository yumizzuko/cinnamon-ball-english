# The `menu/ne_00..09.cbt` sheets (the "font" screen: おたのしみに!, グレープ, Ⓑもどる)

These ten files (ids 23..32, consecutive in the ROM) are the graphics the
game's remaining untranslated UI words come from. They are **not textures**:
no `NTEX` magic, no palette, no paired `.tex`, and no Shift-JIS copy of those
words anywhere in the ROM (searched the whole file set). That is why the words
showed up as "font" text in the playtests.

## Container: solved

`tools/cbt_codec.py` reads it.

```
0x00  32-byte header, u16 little endian
        [0] end offset of the pixel data (0x7390 for ne_00)
        [1] 0, or 1 on ne_02
        [2] 8
        [3] cell count + 1
        [4] 0x0702
        [5..11] zero
        [12] canvas width   (256; 128 on ne_02)
        [13] canvas height  (256; 64 on ne_02)
        [14..15] zero
0x20  (count-1) cell records, 16 bytes each:
        offset, ?, x, y, w, h, 0, 0
      offset is an ABSOLUTE file offset; the blocks are packed back to back.
```

The blocks are **2bpp**: consecutive offsets differ by exactly `w*h/4`
(checked on 64x32 = 512 B, 32x32 = 256 B, 16x16 = 64 B, 8x8 = 16 B), i.e. a
row stride of `w/4` bytes. ne_00 has 41 cells, data 0x2B0..0x7390, and 696
bytes after it that the table does not reference (sparse pixel rows; left
alone).

Cell inventory (all ten files, same structure):

| file | canvas | cells |
|------|--------|-------|
| ne_00 | 256x256 | 41 |
| ne_01 | 256x256 | 39 |
| ne_02 | 128x64  | 44 (variant: header[1]=1, offsets are not w*h/4 packed) |
| ne_03 | 256x256 | 25 |
| ne_04 | 256x256 | 53 |
| ne_05 | 256x256 | 15 |
| ne_06 | 256x256 | 29 |
| ne_07 | 256x256 | 40 |
| ne_08 | 256x256 | 49 |
| ne_09 | 256x256 | 30 |

## Pixel mapping: NOT solved

Every decode tried so far is wrong in a recognisable way:

* 4bpp or 8bpp, 256 wide, straight from 0x2B0 - the card art at the top of
  the sheet comes out clean and readable, but the rows holding the text
  collapse into 1-2 px bands (the text is interleaved at a much finer grain
  than a row-major block).
* 2bpp, 256 wide - one clean full-width card at the top, text rows smeared.
* 2bpp/4bpp, 128 or 64 wide - a narrow clean card, text rows still banded.
* DS 8x8 tile order (16-byte tiles) within each cell, with the cells pasted at
  their `(x, y)`: text-like structures appear but are sheared, i.e. the tile
  order inside a cell is not plain row-major either.
* column-major, and transposed variants: worse.

So the container, the cell table and each block's *size* are known exactly;
how the block's bits become a picture is not, and no text can be repainted
until it is.

## Next step (the plan as soon as the mapping is known)

1. `Cbt.block_bytes(cell)` / `replace_block(cell, pixels)` already write a
   same-size block back, so no file ever changes length - nothing moves.
2. Identify the word cells (おたのしみに!, グレープ, Ⓑもどる, and whatever
   else lives in the ten sheets), repaint them with Comic Neue Bold at the
   cell's pixel height with a 1 px rim (the same look as the stage cards'
   lettering), 4 colours in the 2bpp nibbles.
3. Rebuild, verify the sizes are untouched and the file diffs are confined to
   the repainted blocks, then record it in `BUILD.txt`.

The one experiment that would settle the mapping without guesswork: a probe
build with a few cells painted in a solid marker colour, played once to see
which part of the screen the marker lands on and its shape. That tells us the
bit order and the placement in one go.

`tools/probe_ne.py` builds that probe as `ne_probe.nds` from the English build
(so the rest of the game still reads in English) by patching the nine 2bpp
sheets in place - the ROM stays 16,777,216 bytes and only those blocks change.
Same plan in every sheet: cells 0..5 solid colour 3 (0xff bytes), cells 6 and 7
transparent (0x00), cells 24..26 colour 2 (0xaa), cells 30 and 31 colour 1
(0x55). ne_02 is skipped: it is the 128x64 variant whose blocks are not
w*h/4 packed.
