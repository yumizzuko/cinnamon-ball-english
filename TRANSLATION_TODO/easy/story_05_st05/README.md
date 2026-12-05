# Story page - stage 5 (Park)

| | |
|---|---|
| ROM path | `menu/sp_st05_txt0.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 415 used, **353 spare** |
| Ink colour | `#846BE7` |
| Where | Story mode, between stages. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | シナモンと エスプレッソが | **As Cinnamoroll and Espresso** |
| 2 | ギターを はこぼうとしていると | **were carrying the guitar,** |
| 3 | カプチーノが いそいで やってきました | **Cappuccino came running up.** |
| 4 |  | **** |
| 5 | 「どうしたの？ そんなにいそいで」 | **"What's wrong? Why the hurry?"** |
| 6 | とシナモンが カプチーノにきくと | **Cinnamoroll asked Cappuccino.** |
| 7 | 「あのね なぜか シフォンが | **"Well... for some reason Chiffon** |
| 8 | スキーじょうに いるみたいなんだ」 | **seems to be at the ski resort."** |

## Notes

- Some quotes run across two or more lines: the art opens the bracket on the first line and closes it on the last, and the quote marks in the table follow that exactly. Do not add a closing mark to the earlier lines.
- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- The page has ten ruled slots at a fixed pitch. Put each line where its kana was, and leave the blank slots empty.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.



**Done - patched into the build.** `menu/sp_st05_txt0.tex` is set from `TRANSLATION_TODO/easy/story_05_st05/sp_st05_txt0 (2).png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.