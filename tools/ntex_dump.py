# STATUS: handy CLI, not a build step - decode one .tex to PNG
"""Dump an NTEX texture to PNG (RGB, native size).

    python3 ntex_dump.py in.tex out.png [--layout tiled|linear]

Layout is guessed from the filename (see ntex_codec.guess_layout); override it
with --layout when a texture decodes to garbage.
"""
import sys

from ntex_codec import NTex


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    src, dst = argv[1], argv[2]
    layout = None
    if '--layout' in argv:
        layout = argv[argv.index('--layout') + 1]
    t = NTex(src, layout=layout)
    t.to_image().save(dst)
    print('%s: %dx%d %dbpp %s %d colours -> %s'
          % (src, t.w, t.h, t.bpp, t.layout, t.colors, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
