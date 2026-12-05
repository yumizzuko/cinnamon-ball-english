# STATUS: one-off helper - rebuilds TRANSLATION_TODO/, do not run over the hand-edited folders
"""Write TRANSLATION_TODO/: what Japanese art is left, and who edits what.

Read-only with respect to the game: it decodes textures from the retail ROM and
writes only into TRANSLATION_TODO/.  Every entry that is a plain picture (no
cell bank, or one with room to spare) gets its own folder with the picture, a
2x copy and a README holding the context and the English to write.  The entries
that are near-full tile atlases are listed in TRANSLATION_TODO/hard/README.md
as Buffy's job, because repainting them needs the --set-tiles route.

    python tools/make_translation_todo.py
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ndspy.rom

from ntex_codec import NTex
from ctb_codec import CellBank, assemble

ROM = ('Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise '
       '(Japan).nds')
OUT = 'TRANSLATION_TODO'

# slug, rom path, title, where it appears, colour hint
BANNERS = [
    ('menu_fg_00', 'menu/fg_00', 'Friends games card',
     'Main menu, the big card that opens the friends mini-games.',
     ['フレンズゲーム', 'フレンズたちのミニゲームであそべるよ！'],
     ['FRIENDS\' GAMES', 'Play mini-games with all your friends!']),
    ('menu_ss_00', 'menu/ss_00', 'Free play banner',
     'Main menu, the "free play" card (replay cleared stages).',
     ['フリープレイ', 'いちどクリアしたステージを', 'なんどでもあそべるよ！'],
     ['FREE PLAY', 'Play any stage you have cleared,', 'as often as you like!']),
    ('menu_nu_01', 'menu/nu_01', 'Colouring screen buttons',
     'The colouring screen: the clear button (top right) and the back '
     'button (bottom right).',
     ['クリア', 'B もどる'],
     ['CLEAR', 'B BACK']),
    ('menu_nu_03', 'menu/nu_03', 'Clear the colours?',
     'The colouring screen, the prompt shown before wiping the page.',
     ['ぬりえのいろを', 'クリアしますか？', 'はい', 'いいえ'],
     ['Clear the colours', 'on this page?', 'Yes', 'No']),
    ('menu_sa_00', 'menu/sa_00', 'Sweets album banner',
     'The sweets/album screen heading.',
     ['スイーツアルバム'],
     ['SWEETS ALBUM']),
    ('menu_sl_00', 'menu/sl_00', 'Save data cannot be read',
     'Save screen, when the card cannot be read at boot.',
     ['セーブデータを よみこめません',
      'でんげんを きって カードを さしなおしてから',
      'もういちど きどうしてください'],
     ['Couldn\'t load the save data.',
      'Turn the power off, put the game card back in,',
      'then start the game again.']),
    ('menu_sl_01', 'menu/sl_01', 'Save data is corrupted',
     'Save screen, when the save file is damaged.',
     ['セーブデータが こわれています',
      'ざんねんですが はじめから やりなおしです'],
     ['The save data is corrupted.',
      'Sorry - you will have to start again from the beginning.']),
    ('menu_sl_02', 'menu/sl_02', 'Clear save data?',
     'Save screen, the delete-data prompt.',
     ['セーブデータを クリアしますか？', 'はい', 'いいえ'],
     ['Clear the save data?', 'Yes', 'No']),
    ('menu_sl_03', 'menu/sl_03', 'Clear save data warning',
     'Save screen, the second delete-data prompt (cannot be undone).',
     ['いちどクリアしたセーブデータは',
      'もとにもどすことが できません',
      'ほんとうに クリアしますか？', 'はい', 'いいえ'],
     ['Once save data is cleared',
      'it cannot be brought back.',
      'Really clear it?', 'Yes', 'No']),
    ('menu_sl_04', 'menu/sl_04', 'Save data cleared',
     'Save screen, after deleting the save.',
     ['セーブデータを クリアしました'],
     ['The save data has been cleared.']),
    ('menu_ss_03', 'menu/ss_03', 'Stage select text sheet',
     'The stage-select screen: the stage list, the difficulty prompt and the '
     'return-to-menu prompt. Check it on screen first - the stage names may '
     'already come from the word bank that is translated.',
     ['ぼくじょう', 'カプチーノのいえ', 'もり', 'としょかん', 'がっきや',
      'スキーじょう', 'マジックショップ', 'こうえん', 'おもちゃや', 'かいがん',
      'カプチーノゲーム', 'みるくゲーム', 'シフォンゲーム',
      'エスプレッソゲーム', 'モカゲーム', 'サッカー', 'もぐらたたき',
      'たからばこ', '??????', 'むずかしさをえらんでね', 'かんたん', 'ふつう',
      'むずかしい',
      'メニューにもどりますか？', 'はい', 'いいえ'],
     ['RANCH', "CAPPUCCINO'S HOUSE", 'FOREST', 'LIBRARY', 'MUSIC SHOP',
      'SKI RESORT', 'MAGIC SHOP', 'PARK', 'TOY SHOP', 'BEACH',
      'CAPPUCCINO GAME', 'MILK GAME', 'CHIFFON GAME',
      'ESPRESSO GAME', 'MOCHA GAME', 'FOOTBALL', 'WHACK-A-MOLE',
      'TREASURE CHEST', '??????', 'Pick a difficulty', 'Easy', 'Normal',
      'Hard',
      'Return to the menu?', 'Yes', 'No']),
    ('menu_st_10', 'menu/st_10', 'Rocket Company wordmark',
     'Credits, the company name page.',
     ['ロケットカンパニー'],
     ['Rocket Company']),
    ('menu_fg_00__', 'menu/fg_00__', 'Friends games card (greyed out)',
     'The same card in the greyed-out state, shown before the mode is open.',
     ['フレンズゲーム', 'フレンズたちのミニゲームであそべるよ！'],
     ["FRIENDS' GAMES", 'Play mini-games with all your friends!']),
    ('menu_nm_00', 'menu/nm_00', 'Colouring card',
     'Main menu, the card that opens the colouring mode.',
     ['たのしいぬりえ', 'シナモンとフレンズたちの', 'ぬりえがあそべるよ！'],
     ['COLOURING', 'Colour in pictures with Cinnamoroll',
      'and all his friends!']),
    ('menu_hm_01', 'menu/hm_01', 'Main menu buttons',
     'The whole main-menu art - every button, normal and greyed out.',
     ['ストーリーモード', 'フレンズゲーム', 'たのしいぬりえ', 'スイーツアルバム',
      'ハイスコアブック', 'フリープレイ'],
     ['STORY MODE', "FRIENDS' GAMES", 'COLOURING', 'SWEETS ALBUM',
      'HIGH SCORE BOOK', 'FREE PLAY']),
    ('menu_hb_00', 'menu/hb_00', 'High score book heading',
     'The high-score table screen; the numbers are drawn separately.',
     ['ハイスコアブック'],
     ['HIGH SCORE BOOK']),
    ('menu_hb_01', 'menu/hb_01', 'Story replay panel',
     'Story mode, the panel that replays a story you have already seen.',
     ['かみしばい', 'いままでにみたおはなしがみられるよ！'],
     ['STORY SHOW', 'Watch the stories you have seen so far!']),
    ('menu_ds_01', 'menu/ds_01', 'Bookmark select',
     'The save-slot screen, where you pick which bookmark to save into.',
     ['しおりをえらんでね', 'しおり1', 'しおり2', 'しおり3'],
     ['Choose a bookmark', 'Bookmark 1', 'Bookmark 2', 'Bookmark 3']),
    ('menu_nm_03', 'menu/nm_03', 'Colouring picture titles',
     'The colouring mode, the list of the twelve pictures (one still locked).',
     ['シナモンとカラフル', 'フルーツボーイ', 'ゆめのおさんぽ', 'おかしづくり',
      'あさひのりんご', 'ほうきにのって', 'おひるね', 'プレゼント', 'なかよし',
      'おちゃの… (unclear)', '??????'],
     ['CINNAMOROLL & FRIENDS', 'FRUIT BOY', 'DREAM WALK', 'SWEET MAKING',
      'MORNING APPLE', 'ON A BROOM', 'NAP TIME', 'PRESENT', 'GOOD FRIENDS',
      'TEA TIME (check the art)', '??????']),
    ('menu_ti_01', 'menu/ti_01', 'Title credits',
     'Title screen, the copyright line under the logo.',
     ['©2007 ロケットカンパニー'],
     ['©2007 Rocket Company']),
]

# slug, rom path, story text (one entry per ruled line, '' = blank slot)
STORIES = [
    ('story_01_st01', 'menu/sp_st01_txt0', 'Story page - stage 1 (Ranch)',
     ['「よかった これでおいしい」', '「ケーキが つくれるよ♪」',
      'とても うれしそうなシナモン', '「カプチーノは どこにいるんだろう」',
      'シナモンは きょろきょろしていましたが', 'はっと かおをあげて いいました',
      '「もしかして まだ ねてたりして！」', ''],
     ['"Good - now we can make"', '"a yummy cake!♪"',
      'Cinnamoroll looks so happy.', '"Where could Cappuccino be?"',
      'Cinnamoroll looks all around,', 'then suddenly looks up and says,',
      '"Don\'t tell me he\'s still asleep?!"', '']),
    ('story_02_st02', 'menu/sp_st02_txt0', 'Story page - stage 2 (School)',
     ['「あれー もうそんなじかん？」', 'カプチーノは のんびりと いいました',
      '「そうだ シナモン ケーキに」', '「きいちごを のせようとおもうんだけど」',
      '「いっしょに とりにいってくれる？」', '「うん いいよ♪」', '', ''],
     ['"Oh - is it that late already?"', 'Cappuccino says, very relaxed.',
      '"That\'s right, Cinnamoroll - I want"', '"to put strawberries on the cake."',
      '"Will you come and pick some with me?"', '"Sure, of course!♪"', '', '']),
    ('story_03_st03', 'menu/sp_st03_txt0', 'Story page - stage 3 (Ski resort)',
     ['たくさんの きいちごを かけながら', 'カプチーノが いいました',
      '「エスプレッソのほうは」', '「ぜんぶ あつまったかな？」',
      'シナモンは ふと おもいだしました', '「そういえば としょかんにいくのを」',
      '「みかけたよ ちょっと いってくるね！」', ''],
     ['Picking lots of strawberries,', 'Cappuccino said:',
      '"Have we got all the"', '"espresso together yet?"',
      'Cinnamoroll suddenly remembered.', '"Oh, that\'s right - I saw him"',
      '"heading to the library. I\'ll go!"', '']),
    ('story_04_st04', 'menu/sp_st04_txt0', 'Story page - stage 4 (Magic shop)',
     ['「ねえ エスプレッソ」', '「ガッツキは ぜんぶ あつまった？」',
      'シナモンは ワクワクしながら ききました', '',
      '「これからギターを とりにいくんだ」', '「それで ぜんぶだよ」',
      'えっへんと エスプレッソ', '「じゃあ ボクも てつだうね♪」'],
     ['"Hey, Espresso -"', '"have you got all the gattsuki?"',
      'Cinnamoroll asked, all excited.', '',
      '"I\'m just off to fetch the guitar."', '"Then that\'s everything."',
      'Espresso puffs out his chest.', '"Then I\'ll help too!♪"']),
    ('story_05_st05', 'menu/sp_st05_txt0', 'Story page - stage 5 (Park)',
     ['シナモンと エスプレッソが', 'ギターを はこぼうとしていると',
      'カプチーノが いそいで やってきました', '',
      '「どうしたの？ そんなにいそいで」', 'とシナモンが カプチーノにきくと',
      '「あのね なぜか シフォンが」', '「スキーじょうに いるみたいなんだ」'],
     ['As Cinnamoroll and Espresso', 'were carrying the guitar,',
      'Cappuccino came running up.', '',
      '"What\'s wrong? Why the hurry?"', 'Cinnamoroll asked Cappuccino.',
      '"Well... for some reason Chiffon"', '"seems to be at the ski resort."']),
    ('story_06_st06', 'menu/sp_st06_txt0', 'Story page - stage 6 (Toy shop)',
     ['「どうしたの？ シフォン」', 'シナモンは シフォンに ききました', '',
      '「とんがりぼうしを おとしちゃったの」', '「さがしたんだけど みつからなくて」',
      'しょんぼりしている シフォン', '「じゃあ もういちど かいさいにいこう！」',
      'シナモンは にっこりといいました'],
     ['"What\'s wrong, Chiffon?"', 'Cinnamoroll asked her.', '',
      '"I dropped my pointy hat."', '"I looked everywhere, but I can\'t find it."',
      'Chiffon looks down in the dumps.', '"Then let\'s go and look again!"',
      'Cinnamoroll said with a big smile.']),
    ('story_07_st07', 'menu/sp_st07_txt0', 'Story page - stage 7 (Faraway land)',
     ['とんがりぼうしを かぶって', 'ごきげんの シフォン',
      '「さあ あとは ミルクを」', '「よんでこなくっちゃね！」', '',
      '「そうだね♪ おうちにいるかな？」', 'というシナモンに カプチーノがいいました',
      '「たぶん こうえんに いるとおもうよ」'],
     ['Wearing her pointy hat,', 'Chiffon is in a great mood.',
      '"Right - now we need Milk,"', '"so we\'d better call her!"', '',
      '"Yeah!♪ Wonder if she\'s home?"', 'said Cinnamoroll, and Cappuccino replied,',
      '"She\'s probably at the park."']),
    ('story_08_st08', 'menu/sp_st08_txt0', 'Story page - stage 8',
     ['「これで みんなそろったね！」', '「じゅんびを はじめようか♪」',
      'みんなが にっこりうなずきます', '', 'エスプレッソが ふと いいました',
      '「なにか わすれてるきがするなあ」', 'すると シナモンが とびあがりました',
      '「プレゼント わすれてた～！」'],
     ['"Now we\'re all together!"', '"Shall we start getting ready?♪"',
      'Everyone nods with a smile.', '', 'Espresso suddenly said:',
      '"I feel like we\'ve forgotten something."', 'Then Cinnamoroll jumped up:',
      '"The presents - I forgot the presents!"']),
    ('story_09_st09', 'menu/sp_st09_txt0', 'Story page - stage 9',
     ['「マジックの れんしゅうしなくちゃ！」', 'おおいそぎで はしっていく シフォン',
      '「ボクは ガッツキを よういするよ」', 'エスプレッソが シフォンに おいかけます', '',
      '「ボクたちは じゅんびをしてるから」', '「シナモンは モカのところに いっててね」',
      '「わかった♪」'],
     ['"I have to practise my magic!"', 'Chiffon rushes off in a hurry.',
      '"I\'ll get the gattsuki ready."', 'Espresso chases after Chiffon.', '',
      '"We\'ll get everything ready,"', '"so Cinnamoroll, go and see Mocha!"',
      '"Okay!♪"']),
    ('story_10_st10_1', 'menu/sp_st10_1_txt0', 'Story page - stage 10, part 1',
     ['「ねえ まだあけちゃ ダメなの？」', 'シナモンは モカに',
      'めをとじてと おねがいしていました', '「はい めを あけていいよ」',
      'モカは そっとめを あけます', '', '', '', '', ''],
     ['"Hey - can\'t I open my eyes yet?"', 'Cinnamoroll had asked Mocha',
      'to keep her eyes shut.', '"Okay - you can open them now."',
      'Mocha slowly opens her eyes.', '', '', '', '', '']),
    ('story_10_st10_22', 'menu/sp_st10_22_txt0', 'Story page - stage 10, finale',
     ['みなみのしまに モカを しょうたいした', 'シナモンと フレンズ', '',
      'すてきな えんそうを かなでて', 'おおきなケーキを かかえながら',
      'みんなは いいました', '', '「おたんじょうび おめでとう モカ！」'],
     ['Cinnamoroll and his friends had invited', 'Mocha to the southern island.', '',
      'Playing a lovely tune', 'and carrying a big cake,',
      'they all said together:', '', '"Happy birthday, Mocha!"']),
    ('story_10_st10_2', 'menu/sp_st10_2_txt0', 'Story page - stage 10, last page',
     ['すると めのまえには', 'フレンズの みんなが いました', '', '', '',
      '', '', '', '', ''],
     ['And there, right in front of her,', 'were all of her friends.',
      '', '', '', '', '', '', '', '']),
]

HARD = [
    ('pinball/event/ev_st0002rule', 128, 128, 9,
     ['Aim for the stars', 'and grab the sweets!',
      'Reach Cappuccino to clear the stage.']),
    ('pinball/event/ev_st0003rule', 128, 128, 2,
     ['Aim for the stars', 'and grab the sweets!',
      'Get the strawberry to clear the stage.']),
    ('pinball/event/ev_st0004rule', 128, 136, 8,
     ['Aim for the stars', 'and grab the sweets!',
      'Reach Espresso to clear the stage.']),
    ('pinball/event/ev_st0005rule', 128, 128, 3,
     ['Aim for the stars', 'and grab the sweets!',
      'Get the guitar to clear the stage.']),
    ('pinball/event/ev_st0006rule', 128, 128, 14,
     ['Aim for the stars', 'and grab the sweets!',
      'Reach Chiffon to clear the stage.']),
    ('pinball/event/ev_st0007rule', 128, 128, 6,
     ['Aim for the stars', 'and grab the sweets!',
      'Get the pointy hat to clear the stage.']),
    ('pinball/event/ev_st0008rule', 128, 120, 2,
     ['Aim for the stars', 'and grab the sweets!',
      'Reach Milk to clear the stage.']),
    ('pinball/event/ev_st0009rule', 128, 128, 5,
     ['Aim for the stars', 'and grab the sweets!',
      'Get the present to clear the stage.']),
    ('pinball/event/ev_st0010rule', 128, 120, 4,
     ['Aim for the stars', 'and grab the sweets!',
      'Reach Mocha to clear the stage.']),
    ('pinball/event/ev_st0101rule', 128, 72, 12,
     ['Before time runs out,', 'get onto every teacup!']),
    ('pinball/event/ev_st0102rule', 128, 72, 1,
     ['Before time runs out,', 'pick the fruit from every tree!']),
    ('pinball/event/ev_st0103rule', 128, 96, 11,
     ['Before time runs out,', 'find Chiffon hiding in the clouds!']),
    ('pinball/event/ev_st0104rule', 128, 72, 15,
     ['Before time runs out,', 'tidy up all the toys!']),
    ('pinball/event/ev_st0105rule', 128, 56, 0,
     ['Before time runs out,', 'head for the goal!']),
    ('pinball/event/ev_st0106rule', 128, 64, 10,
     ['Before time runs out,', 'score 3 goals!']),
    ('pinball/event/ev_st0107rule', 128, 64, 0,
     ['Before time runs out,', 'hit 20 moles!']),
    ('pinball/event/ev_st0108rule', 128, 88, 14,
     ['Before time runs out,', 'open the treasure chests!']),
    ('pinball/event/ev_MultCappuccino', 128, 88, 10,
     ['Cappuccino has come to help!',
      'Join forces and beat the boss!']),
    ('pinball/event/ev_MultChiffon', 128, 88, 14,
     ['Chiffon has come to help!',
      'Join forces and beat the boss!']),
]


def load(rom, ids, path):
    t = NTex(bytes(rom.files[ids[path + '.tex']]), name=path)
    if path + '.ctb' in ids:
        b = CellBank(bytes(rom.files[ids[path + '.ctb']]), name=path)
        img = assemble(t, b)
    else:
        img = t.to_image()
    return t, img.convert('RGB')


def tiles_used(img):
    seen = set()
    for ty in range(img.height // 8):
        for tx in range(img.width // 8):
            seen.add(img.crop((tx * 8, ty * 8, tx * 8 + 8,
                               ty * 8 + 8)).tobytes())
    return len(seen)


def ink_colour(img):
    c = Counter(img.getdata())
    bg = c.most_common(1)[0][0]
    total = float(sum(c.values()))
    cand = [(col, n) for col, n in c.most_common(14)
            if n / total > 0.004]
    best = min(cand, key=lambda t: 0.299 * t[0][0] + 0.587 * t[0][1]
               + 0.114 * t[0][2])[0]
    return '#%02X%02X%02X' % best


def write_entry(rom, ids, slug, path, title, where, jp, en, kind):
    t, img = load(rom, ids, path)
    cap = (t.w // 8) * (t.h // 8)
    used = tiles_used(img)
    d = os.path.join(OUT, 'easy', slug)
    os.makedirs(d, exist_ok=True)
    name = os.path.basename(path)
    img.save(os.path.join(d, name + '.png'))
    img.resize((img.width * 2, img.height * 2)).save(
        os.path.join(d, name + '_x2.png'))
    lines = []
    lines.append('# %s\n' % title)
    lines.append('| | |')
    lines.append('|---|---|')
    lines.append('| ROM path | `%s.tex` |' % path)
    lines.append('| Picture | %d x %d px, %s |'
                 % (t.w, t.h,
                    'assembled from a cell bank' if path + '.ctb' in ids
                    else 'plain texture'))
    lines.append('| Atlas | %d tiles, %d used, **%d spare** |'
                 % (cap, used, cap - used))
    lines.append('| Ink colour | `%s` |' % ink_colour(img))
    lines.append('| Where | %s |' % where)
    lines.append('| Reinjected with | `--set` (no cell bank of its own, so '
                 'the picture just has to keep this size) |'
                 if path + '.ctb' not in ids else
                 '| Reinjected with | `--set-tiles` (needs to stay inside the '
                 '%d-tile atlas) |' % cap)
    lines.append('')
    lines.append('## What to write\n')
    lines.append('| line | Japanese | English |')
    lines.append('|---|---|---|')
    for i, (j, e) in enumerate(zip(jp, en), 1):
        lines.append('| %d | %s | **%s** |' % (i, j, e))
    lines.append('')
    lines.append('## Notes\n')
    lines.append('- Keep the same line breaks as the table: the game draws '
                 'this picture as it is, so a line that runs past the '
                 'original one can run into the art beside it.')
    lines.append('- Comic Neue Bold at the same cap height as the kana is '
                 'the closest match; the ink colour above is the one to use.')
    if kind == 'story':
        lines.append('- The page has ten ruled slots at a fixed pitch. Put '
                     'each line where its kana was, and leave the blank '
                     'slots empty.')
    lines.append('- Save over `<name>.png` in this folder, then tell me and '
                 'I will patch and verify it.')
    lines.append('')
    with open(os.path.join(d, 'README.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    return cap, used



CREDITS = [
    ('menu/st_00', 'キャラクターていきょう', 'Characters provided by'),
    ('menu/st_01', 'システムプログラム', 'System Program'),
    ('menu/st_02', 'プログラム', 'Program'),
    ('menu/st_03', 'グラフィック', 'Graphics'),
    ('menu/st_04', 'サウンド / ボイス', 'Sound / Voice'),
    ('menu/st_05', 'スペシャルサンクス', 'Special Thanks'),
    ('menu/st_06', 'セールス&プロモーション / サブディレクター',
     'Sales & Promotion / Sub-director'),
    ('menu/st_07', 'ディレクター', 'Director'),
    ('menu/st_08', 'プロデューサー', 'Producer'),
    ('menu/st_09', 'エグゼクティブプロデューサー', 'Executive Producer'),
    ('menu/st_oshimai', 'おしまい', 'THE END'),
]


def write_credits(rom, ids):
    d = os.path.join(OUT, 'easy', 'credits')
    os.makedirs(d, exist_ok=True)
    rows = []
    for path, jp, en in CREDITS:
        t, img = load(rom, ids, path)
        cap = (t.w // 8) * (t.h // 8)
        used = tiles_used(img)
        name = os.path.basename(path)
        img.save(os.path.join(d, name + '.png'))
        rows.append('| `%s.png` | `%s.tex` | %d x %d | %d | %s | **%s** |'
                    % (name, path, t.w, t.h, cap - used, jp, en))
    lines = ['# Credits pages\n',
             'Eleven plain 256x192 pages and all of them easy. The headings '
             'are the part that is actually in Japanese; the staff names '
             'under them only need romanising, and the spelling of a personal '
             'name is your call, so I have not guessed at those.\n',
             '| picture | ROM path | atlas | spare tiles | Japanese | English |',
             '|---|---|---|---|---|---|']
    lines += rows
    lines.append('')
    lines.append('Romanised names I could read off the art: `st_01` Sasaki '
                 'Takayuki, `st_07` Kobayashi Kouichi, `st_08` Saitou Hiroshi, '
                 '`st_09` Iida Shuuhei.')
    lines.append('')
    lines.append('`st_oshimai` is the single word shown when the story ends.')
    lines.append('')
    with open(os.path.join(d, 'README.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    return len(CREDITS)


def main():
    rom = ndspy.rom.NintendoDSRom.fromFile(ROM)
    ids = {rom.filenames.filenameOf(i): i for i in range(len(rom.files))}
    os.makedirs(os.path.join(OUT, 'easy'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'hard'), exist_ok=True)
    rows = []
    for slug, path, title, where, jp, en in BANNERS:
        cap, used = write_entry(rom, ids, slug, path, title, where, jp, en,
                                'banner')
        rows.append((path, '%dx%d' % (cap * 8 // (cap * 8 // cap), 0), cap,
                     cap - used, title, 'you'))
    ncred = write_credits(rom, ids)
    srows = []
    for slug, path, title, jp, en in STORIES:
        cap, used = write_entry(rom, ids, slug, path, title,
                                'Story mode, between stages.', jp, en, 'story')
        srows.append((path, cap, cap - used, title))

    # the master list
    out = []
    out.append('# What is still in Japanese\n')
    out.append('Scanned every texture in the retail ROM (542 of them) and '
               'pulled out the ones that still carry Japanese art. Nothing '
               'in the build has been changed for this - it is a to-do list.\n')
    out.append('The **spare tiles** column is how much room the atlas has '
               'left after the retail art: a plain picture has no limit, but '
               'a tile atlas needs the new art to fit inside `capacity`. '
               'That number is what decides whether a screen is easy.\n')
    out.append('## Easy - yours to edit\n')
    out.append('Plain 256x192 pages with hundreds of spare tiles: open the '
               'PNG in any editor, paint over the kana, save. Each has its '
               'own folder under `easy/` with the picture and a README '
               'holding the context and the English to write.\n')
    out.append('| folder | ROM texture | atlas | spare tiles | what |')
    out.append('|---|---|---|---|---|')
    for slug, path, title, where, jp, en in BANNERS:
        t, img = load(rom, ids, path)
        cap = (t.w // 8) * (t.h // 8)
        used = tiles_used(img)
        out.append('| `easy/%s` | `%s.tex` | %d x %d | %d | %s |'
                   % (slug, path, t.w, t.h, cap - used, title))
    for slug, path, title, jp, en in STORIES:
        t, img = load(rom, ids, path)
        cap = (t.w // 8) * (t.h // 8)
        used = tiles_used(img)
        out.append('| `easy/%s` | `%s.tex` | %d x %d | %d | %s |'
                   % (slug, path, t.w, t.h, cap - used, title))
    out.append('')
    out.append('The credits pages (`menu/st_00` .. `menu/st_09`) and the '
               '"The End" page (`menu/st_oshimai`) are plain and easy too, '
               'but the job there is romanising names rather than '
               'translating sentences. They are collected in `easy/credits`.')
    out.append('')
    out.append('## Hard - I will edit these\n')
    out.append('These are tile atlases with almost nothing spare (0 to 15 '
               'tiles free). Repainting them needs the same text-only route I '
               'used for the stage-1 rule card: repaint just the kana boxes on '
               'the retail picture, then `--set-tiles`, with a check that the '
               'result still fits the atlas. **I will do these.** They are '
               'listed in `hard/README.md`.\n')
    out.append('| ROM texture | atlas | spare tiles | English to paint |')
    out.append('|---|---|---|---|')
    for path, w, h, spare, en in HARD:
        out.append('| `%s.tex` | %d x %d | %d | %s |'
                   % (path, w, h, spare, ' / '.join(en)))
    out.append('| `menu/si_00a.tex` | 256 x 192 | - | Rocket Company |')
    out.append('')
    out.append('`menu/si_00a` is the red Rocket Company logo - redrawing a '
               'logo is closer to art than to lettering, so it sits with the '
               'hard ones.\n')
    out.append('## Found by the loosened scan\n')
    out.append('The first pass only flagged rows of five or more glyphs, so '
               'a one- or two-word label had nothing to match. Rerunning the '
               'detector with rows of two, blobs down to five pixels tall and '
               'a one-pixel height tolerance turned up the menu cards and the '
               'short labels below. Every one was checked against the art, and '
               'they are all plain pictures, so they are in `easy/` with their '
               'wording like the rest.\n')
    out.append('| folder | ROM texture | atlas | spare tiles | what |')
    out.append('|---|---|---|---|---|')
    for slug, path, title, where, jp, en in BANNERS:
        if slug not in ('menu_fg_00', 'menu_fg_00__', 'menu_nm_00',
                        'menu_hm_01', 'menu_hb_00', 'menu_hb_01',
                        'menu_ds_01', 'menu_nm_03'):
            continue
        t, img = load(rom, ids, path)
        cap = (t.w // 8) * (t.h // 8)
        used = tiles_used(img)
        out.append('| `easy/%s` | `%s.tex` | %d x %d | %d | %s |'
                   % (slug, path, t.w, t.h, cap - used, title))
    out.append('| `easy/credits` | `menu/st_00` .. `st_09`, `st_oshimai` | '
               '256 x 192 each | 621-692 | credits pages and THE END |')
    out.append('')
    out.append('`menu/hm_00` was on the earlier list and is not text after '
               'all - it is a seven-tile pink tile pattern - so it is dropped. '
               'The friends-games card it was standing in for is `menu/fg_00`. '
               'What the loosened pass could still miss: a label whose glyphs '
               'touch each other merges into one blob and reads as art, so the '
               'only certain check left is the emulator.\n')
    out.append('## Not Japanese, for the record\n')
    out.append('`menu/ds_02`, `menu/hb_02`, `menu/sa_01o` are the digit/symbol '
               'strips; `menu/si_01`, `menu/si_02` are the Sanrio and Delta '
               'Arts logos; `pinball/sweets/*`, `pinball/obj/*`, '
               '`pinball/score/score_sw*` and `pinball/enemy/*` are sprites '
               'with no words on them; `pinball/stage/st0105bg1a` already says '
               'GOAL.\n')
    with open(os.path.join(OUT, 'README.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(out) + '\n')

    hard = ['# Buffy edits these\n',
            'Tile atlases with no room to spare - repainting them has to be '
            'done in code (repaint the kana boxes only, retile with '
            '`--set-tiles`, verify the tile count and that the texture keeps '
            'its retail size). Do not hand-edit these in an image editor: a '
            'full repaint needs two to three times the atlas and that is what '
            'caused the SELECT noise bug.\n',
            '| ROM texture | atlas | spare tiles | English to paint |',
            '|---|---|---|---|']
    for path, w, h, spare, en in HARD:
        hard.append('| `%s.tex` | %d x %d | %d | %s |'
                    % (path, w, h, spare, ' / '.join(en)))
    hard.append('| `pinball/event/ev_st0001rule.tex` | 128 x 128 | 10 | '
                '**done** - see BUILD.txt |')
    hard.append('| `menu/si_00a.tex` (Rocket Company logo) | 256 x 192 | - | '
                'Rocket Company |')
    hard.append('')
    hard.append('')
    hard.append('Every card also has the small `A すすむ` button in the '
                'bottom right corner; that becomes `A NEXT` with the rest.')
    hard.append('')
    hard.append('Layout is a fixed recipe: line 1 top, the sweet row, the '
                'reward line, then the character line. Because the retail '
                'words sit in fixed boxes, each English line is painted into '
                'the box its kana occupied, in Comic Neue Bold, and the sprite '
                'icons are left exactly where they are.')
    with open(os.path.join(OUT, 'hard', 'README.md'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(hard) + '\n')
    print('wrote %s (%d easy folders, %d credit pages)'
          % (OUT, len(BANNERS) + len(STORIES) + 1, ncred))
    return 0


if __name__ == '__main__':
    sys.exit(main())
