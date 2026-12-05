# Story page - stage 4 (Magic shop)

| | |
|---|---|
| ROM path | `menu/sp_st04_txt0.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 383 used, **385 spare** |
| Ink colour | `#846BE7` |
| Where | Story mode, between stages. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | 「ねえ エスプレッソ | **"Hey, Espresso -** |
| 2 | がっきは ぜんぶ あつまった？」 | **have you got all the instruments?"** |
| 3 | シナモンは ワクワクしながら ききました | **Cinnamoroll asked, all excited.** |
| 4 |  | **** |
| 5 | 「これからギターを とりにいくんだ | **"I'm just off to fetch the guitar -** |
| 6 | それで ぜんぶだよ」 | **then that's everything."** |
| 7 | えっへんと エスプレッソ | **Espresso puffs out his chest.** |
| 8 | 「じゃあ ボクも てつだうね♪」 | **"Then I'll help too!♪"** |

## Notes

- Some quotes run across two or more lines: the art opens the bracket on the first line and closes it on the last, and the quote marks in the table follow that exactly. Do not add a closing mark to the earlier lines.
- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- The page has ten ruled slots at a fixed pitch. Put each line where its kana was, and leave the blank slots empty.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.



**Done - patched into the build.** `menu/sp_st04_txt0.tex` is set from `TRANSLATION_TODO/easy/story_04_st04/sp_st04_txt0 (2).png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.