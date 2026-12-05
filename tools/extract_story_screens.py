# STATUS: one-off helper - extracted the story screens to translated images/
"""Extract the story-mode screens as editable PNGs for "translated images/story mode/screens/".

Two kinds of ROM asset end up on these screens:

  * tile-atlas screens - a small NTEX tile atlas plus a CT01 cell bank
    (".ctb") that says which tile goes where.  The picture the DS shows is
    assembled from the two, at 1:1, and is what you edit.  Put it back with
    nds_repack.py --set-cell, which repacks the tiles and rewrites the ctb.
  * plain textures - one NTEX, shown at 1:1.  Edit and put back with --set.

Run from the project root:

    python tools/extract_story_screens.py                 # the screenshots' screens
    python tools/extract_story_screens.py --all-stages    # every stage rule/start card
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from PIL import Image
from ntex_codec import NTex
from ctb_codec import CellBank, assemble

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
OUT = os.path.join('translated images', 'story mode', 'screens')

# (output name, ROM base path, note)
SCREENS = [
    ('01_tutorial_card',      'pinball/event/ev_tutorial',      'controls card, title "How to play"'),
    ('02_rule_card_stage1',   'pinball/event/ev_st0001rule',    'stage 1 rule card'),
    ('03_stage_start_stage1', 'pinball/event/ev_st0001start',   'stage 1 banner + START!'),
    ('04_sweets_get',         'pinball/event/ev_sweetsget',     '"Sweets Get!" banner'),
    ('05_stage_clear',        'pinball/event/ev_stageclear',    '"Stage Clear!" banner'),
    ('06_score_page',         'menu/re_00',                     'score page labels (Score:, Total)'),
    ('07_score_header',       'pinball/event/ev_scoremenu',     '"Score" header'),
    ('08_new_coloring',       'pinball/event/ev_nurieunlock',   'new coloring page message'),
    ('09_unlock_messages',    'menu/re_unlock',                 'unlock message lines (atlas)'),
    ('10_stage_names',        'menu/hb_03',                     'stage-name word atlas'),
    ('11_blow_hint',          'pinball/effect/effect_foofoo',   '"blow, blow" mic hint'),
    ('12_items_card_icons',   'menu/re_icon_s_o',               'item silhouettes on the items & friends card'),
]

# The "items and friends" card prints ゲットしたアイテムとフレンズ from three
# segments cut into the right-hand pocket of one texture and laid end to end on
# a single line, which is why each of them stops mid-word.  The boxes are raw
# 1:1 atlas pixels: they only hold while that texture is 256x192 and its tiles
# keep this layout, so write_card_text_reference() stops with a message instead
# of quietly emitting a wrong picture if the atlas is ever re-exported.
CARD_SOURCE = 'menu/re_unlock.tex'
CARD_CHUNKS = [(173, 56, 215, 70),    # ゲットし
               (168, 71, 215, 85),    # たアイテ
               (168, 88, 242, 104)]   # ムとフレンズ


def write_card_text_reference(rom, name='13_items_card_text_reference'):
    """Save the card's three message segments joined into the printed line."""
    src = NTex(rom.getFileByName(CARD_SOURCE), name=CARD_SOURCE).to_image()
    if src.size != (256, 192):
        raise SystemExit('%s decoded to %dx%d, not 256x192: re-measure '
                         'CARD_CHUNKS' % (CARD_SOURCE, src.width, src.height))
    pieces = [src.crop((x0, y0, x1 + 1, y1 + 1))
              for x0, y0, x1, y1 in CARD_CHUNKS]
    out = Image.new(src.mode,
                    (sum(p.width for p in pieces),
                     max(p.height for p in pieces)),
                    src.getpixel((0, 0)))
    x = 0
    for piece in pieces:
        out.paste(piece, (x, 0))
        x += piece.width
    out.save(os.path.join(OUT, name + '.png'))
    print('%-26s %3dx%-3d  %-34s %s'
          % (name, out.width, out.height, CARD_SOURCE, 'segments joined'))


def all_stage_cards(rom):
    out = []
    for i in range(1, 19):
        for kind in ('rule', 'start'):
            base = 'pinball/event/ev_st%04d%s' % (i, kind)
            try:
                rom.getFileByName(base + '.tex')
            except ValueError:
                continue
            out.append((None, base, 'stage %d %s card' % (i, kind)))
    return out


def main(argv):
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    todo = all_stage_cards(rom) if '--all-stages' in argv else SCREENS
    for name, base, note in todo:
        tex = NTex(rom.getFileByName(base + '.tex'), name=base + '.tex')
        ctb = base + '.ctb'
        try:
            bank = CellBank(rom.getFileByName(ctb), name=ctb)
        except ValueError:
            bank = None
        if bank is not None:
            img = assemble(tex, bank)
            how = '--set-cell %s' % (base + '.tex')
        else:
            img = tex.to_image()
            how = '--set %s' % (base + '.tex')
        if name is None:
            name = os.path.basename(base)
        path = os.path.join(OUT, name + '.png')
        img.save(path)
        print('%-26s %3dx%-3d  %-34s %s' % (name, img.width, img.height,
                                            base, note))
        print('   put back with %s="translated images/story mode/screens/%s.png"' % (how, name))
    extra = ''
    if '--all-stages' not in argv:
        write_card_text_reference(rom)
        extra = ' + 1 joined-text reference'
    print('\n%d screen(s) written to %s%s' % (len(todo), OUT, extra))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
