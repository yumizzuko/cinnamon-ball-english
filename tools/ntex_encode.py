# STATUS: handy CLI, not a build step - encode one PNG to .tex
"""Encode an edited PNG back into the game's NTEX format.

    python3 ntex_encode.py edited.png template.tex out.tex [--repalette] [--layout tiled|linear]

Keep the PNG at the texture's native size (see ntex_dump.py output).
Without --repalette the original palette bytes are preserved and your colours
are mapped onto them, which is what you want if you only repainted using the
game's own colours. With --repalette the palette is rebuilt from your image
(same number of slots: 16 for the text screens, 256 for illustrations), so you
can introduce new colours.
"""
import sys

from PIL import Image

from ntex_codec import NTex


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 2
    src_png, template, out = argv[1], argv[2], argv[3]
    rest = argv[4:]
    repalette = '--repalette' in rest
    layout = rest[rest.index('--layout') + 1] if '--layout' in rest else None
    tex = NTex(template, layout=layout)
    data = tex.encode(Image.open(src_png), repalette=repalette)
    if len(data) != len(tex.raw):
        raise SystemExit('internal error: encoded %d bytes, original %d'
                         % (len(data), len(tex.raw)))
    with open(out, 'wb') as f:
        f.write(data)
    print('encoded %s (%dx%d, %dbpp, %s, palette %s) -> %s'
          % (src_png, tex.w, tex.h, tex.bpp, tex.layout,
             'rebuilt' if repalette else 'preserved', out))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
