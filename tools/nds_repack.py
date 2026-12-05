"""Repack Cinnamoroll NTEX textures into the DS ROM by in-place patching.

The ROM's file allocation table stores two u32 per file; entry offsets satisfy
    file_offset(id) = FAT[2 * id]
(verified against all 923 files of the retail ROM). Textures keep their exact
byte length, so nothing but the replaced file bodies ever changes: FAT, FNT,
ARM9, ARM7, banner and padding are copied through untouched.

Usage
-----
    # prove the pipeline changes nothing: decode every texture, re-encode it,
    # write it back, compare the whole ROM with the original
    python3 nds_repack.py --reencode-all --out build/repack.nds

    # install edited PNGs (ROM path = PNG path)
    python3 nds_repack.py --out build/translated.nds \
        --set menu/opening_txt0.tex=translate/00_intro/edit/opening_txt0.png \
        --set menu/demo_txt0.tex=translate/00_intro/edit/demo_txt0.png

    # inspect the offset table
    python3 nds_repack.py --list | head
"""
import argparse
import hashlib
import os
import struct
import sys

import ndspy.rom as ndsrom
from PIL import Image

from ntex_codec import NTex
from ctb_codec import CellBank, apply as apply_cells
from ctb_codec import apply_from_scratch
from ctb_codec import apply_grown

DEFAULT_ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
               '(Japan).nds')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


class RomImage(object):
    def __init__(self, path):
        self.path = path
        self.raw = bytearray(open(path, 'rb').read())
        self.rom = ndsrom.NintendoDSRom.fromFile(path)
        self.paths = {}
        self._walk(self.rom.filenames, '')
        fnt_off, fnt_size, fat_off, fat_size = struct.unpack_from(
            '<IIII', self.raw, 0x40)
        self.fat_off = fat_off
        self.fat = struct.unpack_from('<%dI' % (fat_size // 4), self.raw, fat_off)
        if len(self.fat) != 2 * len(self.rom.files):
            raise SystemExit('unexpected FAT shape: %d entries for %d files'
                             % (len(self.fat), len(self.rom.files)))

    def _walk(self, folder, prefix):
        for i, name in enumerate(folder.files):
            self.paths[prefix + name] = folder.firstID + i
        for name, sub in folder.folders:
            self._walk(sub, prefix + name + '/')

    def offset(self, rom_path):
        return self.fat[2 * self.paths[rom_path]]

    def data(self, rom_path):
        return bytes(self.rom.getFileByName(rom_path))

    def put(self, rom_path, data):
        old = self.data(rom_path)
        if len(data) != len(old):
            raise SystemExit('%s: new data is %d bytes, ROM slot is %d'
                             % (rom_path, len(data), len(old)))
        off = self.offset(rom_path)
        if self.raw[off:off + len(old)] != old:
            raise SystemExit('%s: ROM bytes at %#x do not match the parsed file'
                             % (rom_path, off))
        self.raw[off:off + len(data)] = data
        return off

    def put_new(self, rom_path, data):
        """Store a file of a different size in the free space at the ROM end.

        Every file keeps its own FAT entry, so a texture that has to grow is
        written past the last file and its entry is repointed; nothing else
        moves.  Same-size writes still go in place (put()).
        """
        if len(data) == len(self.data(rom_path)):
            return self.put(rom_path, data)
        if not isinstance(self.fat, list):
            self.fat = list(self.fat)
        if not hasattr(self, '_tail'):
            ends = [self.fat[2 * i + 1] for i in range(len(self.paths))]
            self._tail = (max(ends) + 0x1F) & ~0x1F
        off = self._tail
        end = off + len(data)
        if end > len(self.raw):
            raise SystemExit('%s: %d bytes do not fit in the free space at the '
                             'end of the ROM' % (rom_path, len(data)))
        self.raw[off:end] = data
        self._tail = (end + 0x1F) & ~0x1F
        i = self.paths[rom_path]
        struct.pack_into('<II', self.raw, self.fat_off + 8 * i, off, end)
        self.fat[2 * i] = off
        self.fat[2 * i + 1] = end
        return off

    def save(self, path):
        with open(path, 'wb') as f:
            f.write(self.raw)


def crc16(data, initial=0xFFFF):
    """CRC-16 used by the NDS header (covers 0x000..0x15D)."""
    crc = initial
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc


def sha(path_or_bytes):
    if isinstance(path_or_bytes, (bytes, bytearray)):
        return hashlib.sha256(bytes(path_or_bytes)).hexdigest()
    return hashlib.sha256(open(path_or_bytes, 'rb').read()).hexdigest()


def _claim(written, rom_path, src):
    """One patch per texture per run: a second line for the same path is skipped."""
    if rom_path in written:
        print('warning: %s already patched from %s in this run - skipping %s'
              % (rom_path, written[rom_path], src))
        return False
    written[rom_path] = src
    return True


def _split_spec(ap, flag, text):
    """Split one ROMPATH=PATH argument, exiting with a usage message if bad."""
    if '=' not in text:
        ap.error('%s expects ROMPATH=PATH, got %r' % (flag, text))
    return text.split('=', 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rom', default=os.path.join(ROOT, DEFAULT_ROM))
    ap.add_argument('--out')
    ap.add_argument('--set', action='append', default=[],
                    metavar='ROMPATH=PNG')
    ap.add_argument('--set-linear', action='append', default=[],
                    metavar='ROMPATH=PNG',
                    help='like --set, but the texture stores its pixels in '
                         'plain row-major order even though its name suggests '
                         'the 8x8-tiled layout (menu/nu_obj.tex does)')
    ap.add_argument('--set-cell', action='append', default=[],
                    metavar='ROMPATH_TEX=PNG',
                    help='composed 8x8-tilemap screen: PNG is the picture the '
                         'game draws (map_w*8 x map_h*8); the tiles are written '
                         'back into the .tex and the matching .ctb is updated '
                         'when a shared tile has to be repointed')
    ap.add_argument('--set-tiles', action='append', default=[],
                    metavar='ROMPATH_TEX=PNG',
                    help='composed screen repainted as a whole: the picture is '
                         'cut into fresh 8x8 tiles and the .ctb is rewritten, '
                         'instead of moving only the cells that changed')
    ap.add_argument('--set-screen', action='append', default=[],
                    metavar='ROMPATH_TEX=PNG',
                    help='composed screen repainted from scratch, growing the '
                         'tile atlas if the new picture needs more tiles than '
                         'it has; the enlarged texture is stored in the free '
                         'space at the end of the ROM')
    ap.add_argument('--reencode-all', action='store_true',
                    help='decode+re-encode every texture with no changes')
    ap.add_argument('--list', action='store_true', help='print ROM paths and offsets')
    ap.add_argument('--title', metavar='TEXT',
                    help='replace the 12-byte game title in the header '
                         '(max 12 ASCII chars, header CRC recomputed)')
    args = ap.parse_args(argv)

    rom = RomImage(args.rom)

    if args.list:
        for p in sorted(rom.paths):
            print('%#010x  %s' % (rom.offset(p), p))
        return 0

    if not args.out:
        ap.error('--out is required')

    changed = 0
    written = {}
    if args.reencode_all:
        targets = [p for p in sorted(rom.paths) if p.lower().endswith('.tex')]
        for p in targets:
            tex = NTex(rom.data(p), name=p)
            rom.put(p, tex.encode(tex.to_image()))
            changed += 1
        print('re-encoded %d textures in place' % changed)

    for spec, lay in ([(s, None) for s in args.set] +
                      [(s, 'linear') for s in args.set_linear]):
        rom_path, png = _split_spec(ap, '--set', spec)
        if rom_path not in rom.paths:
            raise SystemExit('no such ROM file: %s' % rom_path)
        if not _claim(written, rom_path, png):
            continue
        tex = NTex(rom.data(rom_path), layout=lay, name=rom_path)
        img = Image.open(png)
        if img.size != (tex.w, tex.h):
            raise SystemExit('%s is %dx%d, texture %s is %dx%d'
                             % (png, img.size[0], img.size[1], rom_path, tex.w, tex.h))
        off = rom.put(rom_path, tex.encode(img))
        print('patched %-28s at %#010x from %s' % (rom_path, off, png))
        changed += 1

    for spec in args.set_cell:
        rom_path, png = _split_spec(ap, '--set-cell', spec)
        if not rom_path.lower().endswith('.tex'):
            raise SystemExit('--set-cell wants a .tex path, got %s' % rom_path)
        if rom_path not in rom.paths:
            raise SystemExit('no such ROM file: %s' % rom_path)
        ctb_path = rom_path[:-4] + '.ctb'
        if ctb_path not in rom.paths:
            raise SystemExit('%s has no cell bank (%s)' % (rom_path, ctb_path))
        if not _claim(written, rom_path, png):
            continue
        if rom_path[:-4] + '.ctb' in written:
            raise SystemExit('%s: the same cell bank is also patched from %s; '
                             'patch that screen once'
                             % (ctb_path, written[rom_path[:-4] + '.ctb']))
        written[ctb_path] = png
        tex = NTex(rom.data(rom_path), name=rom_path)
        bank = CellBank(rom.data(ctb_path), ctb_path)
        try:
            tex_bytes, ctb_bytes, moved = apply_cells(tex, bank, Image.open(png))
        except ValueError as exc:
            raise SystemExit('%s: %s' % (png, exc))
        if tex_bytes is None:
            print('unchanged %-26s (%s)' % (rom_path, png))
            continue
        off = rom.put(rom_path, tex_bytes)
        print('patched %-26s at %#010x from %s' % (rom_path, off, png))
        if ctb_bytes is not None:
            rom.put(ctb_path, ctb_bytes)
            print('  %d shared-tile cell(s) repointed to another tile in %s'
                  % (moved, ctb_path))
        changed += 1

    for spec in args.set_tiles:
        rom_path, png = _split_spec(ap, '--set-tiles', spec)
        if not rom_path.lower().endswith('.tex'):
            raise SystemExit('--set-tiles wants a .tex path, got %s' % rom_path)
        if rom_path not in rom.paths:
            raise SystemExit('no such ROM file: %s' % rom_path)
        ctb_path = rom_path[:-4] + '.ctb'
        if ctb_path not in rom.paths:
            raise SystemExit('%s has no cell bank (%s)' % (rom_path, ctb_path))
        if not _claim(written, rom_path, png):
            continue
        if ctb_path in written:
            raise SystemExit('%s: the same cell bank is also patched from %s; '
                             'patch that screen once'
                             % (ctb_path, written[ctb_path]))
        written[ctb_path] = png
        tex = NTex(rom.data(rom_path), name=rom_path)
        bank = CellBank(rom.data(ctb_path), ctb_path)
        try:
            tex_bytes, ctb_bytes, n = apply_from_scratch(tex, bank,
                                                         Image.open(png))
        except ValueError as exc:
            raise SystemExit('%s: %s' % (png, exc))
        off = rom.put(rom_path, tex_bytes)
        rom.put(ctb_path, ctb_bytes)
        print('patched %-26s at %#010x from %s (%d tiles)'
              % (rom_path, off, png, n))
        changed += 1

    for spec in args.set_screen:
        rom_path, png = _split_spec(ap, '--set-screen', spec)
        if not rom_path.lower().endswith('.tex'):
            raise SystemExit('--set-screen wants a .tex path, got %s' % rom_path)
        if rom_path not in rom.paths:
            raise SystemExit('no such ROM file: %s' % rom_path)
        ctb_path = rom_path[:-4] + '.ctb'
        if ctb_path not in rom.paths:
            raise SystemExit('%s has no cell bank (%s)' % (rom_path, ctb_path))
        if not _claim(written, rom_path, png):
            continue
        if ctb_path in written:
            raise SystemExit('%s: the same cell bank is also patched from %s; '
                             'patch that screen once'
                             % (ctb_path, written[ctb_path]))
        written[ctb_path] = png
        tex = NTex(rom.data(rom_path), name=rom_path)
        bank = CellBank(rom.data(ctb_path), ctb_path)
        try:
            tex_bytes, ctb_bytes, n, size = apply_grown(
                tex, bank, Image.open(png))
        except ValueError as exc:
            raise SystemExit('%s: %s' % (png, exc))
        grown = ' grown from %dx%d' % (tex.w, tex.h) if size != (tex.w, tex.h) else ''
        off = rom.put_new(rom_path, tex_bytes)
        rom.put(ctb_path, ctb_bytes)
        print('patched %-26s at %#010x from %s (%d tiles, atlas %dx%d%s)'
              % (rom_path, off, png, n, size[0], size[1], grown))
        changed += 1

    if args.title is not None:
        title = args.title.encode('ascii')
        if len(title) > 12:
            ap.error('--title must be at most 12 ASCII characters')
        if crc16(bytes(rom.raw[0:0x15E])) != struct.unpack_from('<H', rom.raw, 0x15E)[0]:
            raise SystemExit('header CRC check failed on the source ROM')
        rom.raw[0:12] = title.ljust(12, bytes(1))
        struct.pack_into('<H', rom.raw, 0x15E, crc16(bytes(rom.raw[0:0x15E])))
        print('title set to %r (header CRC recomputed)' % args.title)

    rom.save(args.out)
    orig_hash = hashlib.sha256(open(args.rom, 'rb').read()).hexdigest()
    new_hash = sha(args.out)
    print('wrote %s (%d bytes)' % (args.out, len(rom.raw)))
    print('original sha256 %s' % orig_hash)
    print('new      sha256 %s' % new_hash)
    print('byte-identical: %s' % (orig_hash == new_hash))
    return 0


if __name__ == '__main__':
    sys.exit(main())
