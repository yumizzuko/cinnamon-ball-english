# STATUS: handy CLI, not a build step - codec round-trip test
"""Round-trip self-test for the NTEX codec.

1. Survey every .tex in the extracted ROM (format, size, layout sanity).
2. decode -> encode -> compare bytes with the original (must be identical).
3. Synthetic edit test: repaint a block, encode, decode, verify the pixels
   changed exactly where expected (proves the encoder really writes pixels).
"""
import os
import sys
from collections import Counter

from PIL import Image

from ntex_codec import NTex

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'dsd_extracted', 'files')
if not os.path.isdir(ROOT):
    sys.exit('no texture dump in dsd_extracted/files; re-extract the ROM first.')


def find_tex(root):
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in sorted(filenames):
            if name.lower().endswith('.tex'):
                yield os.path.join(dirpath, name)


def survey(paths):
    stats = Counter()
    problems = []
    for p in paths:
        try:
            t = NTex(p)
        except Exception as e:
            problems.append((p, 'parse: %s' % e))
            continue
        expect = t.w * t.h if t.bpp == 8 else t.w * t.h // 2
        stats['%dbpp %s' % (t.bpp, 'tiled' if t.tiled else 'linear')] += 1
        stats['fmt 0x%04x' % t.fmt] += 1
        if t.w % 8 or t.h % 8:
            problems.append((p, 'size %dx%d not a multiple of 8' % (t.w, t.h)))
        if expect != t.pix_bytes:
            problems.append((p, 'pixel data %d bytes, expected %d (%dx%d %dbpp)'
                             % (t.pix_bytes, expect, t.w, t.h, t.bpp)))
        if t.colors * 2 != t.pal_bytes:
            problems.append((p, 'palette %d bytes but colour count %d'
                             % (t.pal_bytes, t.colors)))
        if t.data_size != t.pix_bytes:
            problems.append((p, 'header data size %d != actual %d'
                             % (t.data_size, t.pix_bytes)))
    return stats, problems


def roundtrip(paths):
    ok, bad = 0, []
    for p in paths:
        t = NTex(p)
        img = t.to_image()
        data = t.encode(img)
        if data == t.raw:
            ok += 1
        else:
            first = next((i for i in range(min(len(data), len(t.raw)))
                          if data[i] != t.raw[i]), None)
            bad.append((p, len(data), len(t.raw), first))
    return ok, bad


def edit_test(paths, limit=40):
    """Repaint a 16x16 block with another palette colour; verify the result."""
    failures = []
    tested = 0
    for p in paths:
        t = NTex(p)
        if len(t.palette) < 2:
            continue
        img = t.to_image()
        px = img.load()
        alt = t.palette[-1]
        bw, bh = min(16, t.w), min(16, t.h)
        bx, by = (t.w - bw) // 2, (t.h - bh) // 2
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                px[x, y] = alt
        data = t.encode(img)
        t2 = NTex.__new__(NTex)
        open_path = p  # re-parse the encoded bytes through a temp file
        tmp = p + '.selftest.tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        try:
            t2 = NTex(tmp, layout=t.layout)   # temp name defeats the name->layout guess
            img2 = t2.to_image()
        finally:
            os.remove(tmp)
        p2 = img2.load()
        diff = 0
        for y in range(t.h):
            for x in range(t.w):
                if px[x, y] != p2[x, y]:
                    diff += 1
        # only pixels whose colour was not already `alt` may differ
        expected_max = sum(1 for y in range(t.h) for x in range(t.w)
                           if (bx <= x < bx + bw and by <= y < by + bh)
                           and px[x, y] != alt)
        if diff > expected_max:
            failures.append((p, 'decode mismatch: %d pixels differ' % diff))
        if len(data) != len(t.raw):
            failures.append((p, 'size changed %d -> %d' % (len(t.raw), len(data))))
        tested += 1
        if tested >= limit:
            break
    return tested, failures


def main():
    paths = list(find_tex(ROOT))
    print('found %d .tex files under %s' % (len(paths), os.path.normpath(ROOT)))

    stats, problems = survey(paths)
    print('\n-- format survey --')
    for k, v in sorted(stats.items()):
        print('  %-16s %d' % (k, v))
    if problems:
        print('  PROBLEMS:')
        for p, why in problems[:20]:
            print('   %s: %s' % (os.path.basename(p), why))
    else:
        print('  no header/size inconsistencies')

    print('\n-- byte-identical round trip (decode -> PNG -> encode) --')
    ok, bad = roundtrip(paths)
    print('  identical: %d / %d' % (ok, len(paths)))
    for p, got, want, first in bad[:20]:
        print('  FAIL %s: %d != %d bytes, first diff at 0x%x'
              % (os.path.basename(p), got, want, first or 0))

    print('\n-- synthetic edit test --')
    tested, failures = edit_test(paths)
    print('  files tested: %d, failures: %d' % (tested, len(failures)))
    for p, why in failures[:20]:
        print('  FAIL %s: %s' % (os.path.basename(p), why))

    print('\n-- intro files --')
    for name in ('opening', 'opening_txt0', 'demo', 'demo_txt0'):
        p = os.path.join(ROOT, 'menu', name + '.tex')
        t = NTex(p)
        same = t.encode(t.to_image()) == t.raw
        print('  %-14s %dx%d %dbpp %-6s %2d colours  round-trip %s'
              % (name, t.w, t.h, t.bpp, 'tiled' if t.tiled else 'linear',
                 t.colors, 'IDENTICAL' if same else 'DIFFERS'))

    return 0 if (not problems and not bad and not failures) else 1


if __name__ == '__main__':
    sys.exit(main())
