"""Translate the stage rule cards and the stage start banners.

Every stage opens with a rule card (what to do, drawn as kana around the
stage's own icons) and a start banner ("stage 2 - Cappuccino's house" plus
"START!").  Both are tile atlases with next to no spare tiles (st0003rule has
2, st0105rule and st0107rule have none), so they are repainted the way the
five story screens were: start from the RETAIL picture, wipe only the boxes the
kana sit in, draw the English there, and let --set-tiles drop the atlas back to
the retail picture's tile count.

    python tools/paint_stage_cards.py
    # build/stage_cards/*.png are then passed with --set-tiles.

Boxes come from the kana's own extents, measured off each assembled picture, so
the icons and the character art between them never move.  Wording follows the
stage names already used on the stage-select sheet (menu/ss_03) and the rule
text in TRANSLATION_TODO/hard/README.md.
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom
from ntex_codec import NTex
from ctb_codec import CellBank, assemble
import pill_label
from paint_story_cards import mask_of, rim

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, 'Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds')
OUT = os.path.join(ROOT, 'build', 'stage_cards')

WHITE = (255, 255, 255)
BLUE = (99, 156, 198)       # kana ink on every rule card
INK = (74, 132, 255)        # the banner letters' outline
PINK = (247, 115, 132)      # the page behind all of these screens
PILL = (247, 140, 156)      # the (A) pill's own pink

# (box, text, ink, size, align, style, background)
#
# The dessert stages' cards are one template: line 1 either side of the star
# wreath, line 2 left of the sweet icons, line 3 under them, line 4 either side
# of the character, line 5 under it.  The boxes below are that template's.
DESSERT = [
    # stage, reach/get, reward, left kana extent, right kana extent
    (2, 'Reach', 'Cappuccino', (39, 96), (157, 217)),
    (3, 'Get the', 'strawberry', (38, 85), (132, 217)),
    (4, 'Reach', 'Espresso', (38, 108), (157, 217)),
    (5, 'Get the', 'guitar', (47, 81), (128, 213)),
    (6, 'Reach', 'Chiffon', (45, 90), (151, 211)),
    (7, 'Get the', 'pointy hat', (24, 106), (146, 231)),
    (8, 'Reach', 'Milk', (52, 84), (142, 202)),
    (9, 'Get the', 'present', (37, 94), (134, 219)),
    (10, 'Reach', 'Mocha', (56, 77), (138, 198)),
]

RULE_TOP = [
    ((18, 26, 82, 48), 'Aim for', BLUE, 13, 'right', 'plain', WHITE),
    ((136, 26, 240, 48), 'the stars!', BLUE, 13, 'left', 'plain', WHITE),
    ((18, 60, 76, 82), 'Grab the', BLUE, 13, 'right', 'plain', WHITE),
    ((70, 86, 204, 106), 'sweets!', BLUE, 13, 'center', 'plain', WHITE),
]

RULE_PILL = ((0, 0, 0, 0), 'NEXT', WHITE, 12, 'center', 'pill', PILL)

# The eight minigame rule cards: "Time's running out!" on one line (the clock
# icon sits in the middle of it), then the goal, with the stage's own art
# between the halves of the English.
MINI = {
    'st0101': ([
        ((38, 54, 78, 72), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 54, 218, 72), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((16, 87, 138, 106), 'get onto', BLUE, 12, 'right', 'plain', WHITE),
        ((176, 87, 241, 106), 'every teacup!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0102': ([
        ((38, 30, 78, 48), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 30, 218, 48), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((65, 70, 127, 89), 'pick the fruit', BLUE, 12, 'right', 'plain', WHITE),
        ((161, 70, 190, 89), '', BLUE, 12, 'center', 'plain', WHITE),
        ((56, 101, 107, 120), 'from every', BLUE, 12, 'right', 'plain', WHITE),
        ((136, 101, 200, 120), 'tree!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0103': ([
        ((38, 30, 78, 48), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 30, 218, 48), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((29, 70, 55, 89), 'find', BLUE, 12, 'right', 'plain', WHITE),
        ((101, 70, 226, 89), 'Chiffon hiding', BLUE, 12, 'left', 'plain', WHITE),
        ((34, 100, 85, 119), '', BLUE, 12, 'center', 'plain', WHITE),
        ((143, 100, 241, 119), 'in the clouds!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0104': ([
        ((38, 54, 78, 72), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 54, 218, 72), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((21, 87, 72, 106), 'tidy up', BLUE, 12, 'right', 'plain', WHITE),
        ((102, 87, 241, 106), 'all the toys!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0105': ([
        ((38, 54, 78, 72), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 54, 218, 72), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        # the word "GOAL" is already English but it is the middle of the line;
        # the whole row is repainted so it reads as one sentence
        ((20, 83, 238, 110), 'HEAD FOR THE GOAL!', BLUE, 14, 'center', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0106': ([
        ((38, 54, 78, 72), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 54, 218, 72), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((39, 86, 116, 106), 'score 3', BLUE, 12, 'right', 'plain', WHITE),
        ((172, 86, 241, 106), 'goals!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0107': ([
        ((38, 54, 78, 72), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 54, 218, 72), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((27, 79, 116, 104), 'hit 20', BLUE, 12, 'right', 'plain', WHITE),
        ((148, 79, 241, 104), 'moles!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
    'st0108': ([
        ((38, 30, 78, 48), "Time's", BLUE, 12, 'right', 'plain', WHITE),
        ((115, 30, 218, 48), 'running out!', BLUE, 12, 'left', 'plain', WHITE),
        ((26, 68, 232, 92), "there's treasure inside", BLUE, 12, 'center', 'plain', WHITE),
        ((38, 102, 103, 121), 'the chests -', BLUE, 12, 'right', 'plain', WHITE),
        ((150, 102, 241, 121), 'open them!', BLUE, 12, 'left', 'plain', WHITE),
    ], (211, 135, 240, 152)),
}

STARTS = {
    2: 'CAPPUCCINO HOUSE',
    3: 'FOREST',
    4: 'LIBRARY',
    5: 'MUSIC SHOP',
    6: 'SKI RESORT',
    7: 'MAGIC SHOP',
    8: 'PARK',
    9: 'TOY SHOP',
    10: 'BEACH',
    101: 'CAPPUCCINO GAME',
    102: 'MILK GAME',
    103: 'CHIFFON GAME',
    104: 'ESPRESSO GAME',
    105: 'MOCHA GAME',
    106: 'SOCCER GAME',
    107: 'WHACK-A-MOLE GAME',
    108: 'TREASURE HUNT GAME',
}


def dessert(stage, verb, reward, lk, rk):
    return [
        ((lk[0] - 4, 110, lk[1], 132), verb, BLUE, 13, 'right', 'plain', WHITE),
        ((rk[0] - 2, 110, rk[1] + 8, 132), reward, BLUE, 13, 'left', 'plain', WHITE, 5),
        ((66, 137, 194, 159), 'to clear the stage!', BLUE, 13, 'center', 'plain',
         WHITE),
    ]


def build_screens():
    screens = {}
    for stage, verb, reward, lk, rk in DESSERT:
        blocks = list(RULE_TOP) + dessert(stage, verb, reward, lk, rk)
        blocks.append(RULE_PILL)
        screens['pinball/event/ev_st%04drule' % stage] = blocks
    for name, (blocks, pill) in MINI.items():
        screens['pinball/event/ev_%srule' % name] = list(blocks) + [
            (pill, 'NEXT', WHITE, 12, 'center', 'pill', PILL)]
    for stage, label in STARTS.items():
        if stage < 100:
            text = 'STAGE %d - %s' % (stage, label)
        else:
            text = label
        screens['pinball/event/ev_st%04dstart' % stage] = [
            ((5, 1, 251, 25), text, INK, 17, 'center', 'outline', PINK),
            ((105, 93, 251, 127), 'START!', INK, 26, 'center', 'outline', PINK),
        ]
    return screens


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    ok = True
    for tex_path, blocks in build_screens().items():
        i = rom.filenames.idOf(tex_path + '.tex')
        j = rom.filenames.idOf(tex_path + '.ctb')
        tex = NTex(bytes(rom.files[i]), name=tex_path)
        bank = CellBank(bytes(rom.files[j]), name=tex_path)
        img = assemble(tex, bank).convert('RGB')
        cap = (tex.w // 8) * (tex.h // 8)
        for block in blocks:
            box, text, ink, size, align, style, bg = block[:7]
            inset = block[7] if len(block) > 7 else 0
            if style == 'pill':
                # the (A) pill is retail art: pill_label measures it and only
                # repaints the word, so the rim and the badge always survive
                size_used, wbox, at = pill_label.paint(img, text, size)
                print('  %-14s pill %r %d px in x %d..%d y %d..%d at %d,%d'
                      % (tex_path.rsplit('/', 1)[-1], text, size_used,
                         wbox[0], wbox[2], wbox[1], wbox[3], at[0], at[1]))
                continue
            x0, y0, x1, y1 = box
            # the kana's soft edge is a paler ink than the measured pixels, so
            # the wipe reaches one pixel further left and right; nothing but
            # card white sits there
            ImageDraw.Draw(img).rectangle((x0 - 1, y0, x1 + 1, y1), fill=bg)
            if not text:
                continue
            x0 += inset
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
            print('  %-16s size %2d %3dx%-2d at x %3d y %3d  %r'
                  % (os.path.basename(tex_path), size, w, h, ox, oy,
                     text if len(text) < 32 else text[:29] + '...'))
        seen = set()
        for ty in range(img.height // 8):
            for tx in range(img.width // 8):
                seen.add(img.crop((tx * 8, ty * 8, tx * 8 + 8,
                                   ty * 8 + 8)).tobytes())
        dst = os.path.join(OUT, os.path.basename(tex_path) + '.png')
        img.save(dst)
        flag = 'ok' if len(seen) <= cap else 'OVER BUDGET'
        ok = ok and len(seen) <= cap
        print('%-20s %d tiles of %d  %s' % (os.path.basename(tex_path),
                                            len(seen), cap, flag))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
