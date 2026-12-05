# Story page - stage 10, part 1

**Done - patched into the build.** `menu/sp_st10_1_txt0.tex` is set from `TRANSLATION_TODO/easy/story_10_st10_1/sp_st10_1_txt0 (2).png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sp_st10_1_txt0.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 272 used, **496 spare** |
| Ink colour | `#846BE7` |
| Where | Story mode, between stages. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | 「ねえ まだあけちゃ ダメなの？」 | **"Hey - can't I open my eyes yet?"** |
| 2 | シナモンは モカに | **Cinnamoroll had asked Mocha** |
| 3 | めをとじてと おねがいしていました | **to keep her eyes shut.** |
| 4 | 「はい めを あけていいよ」 | **"Okay - you can open them now."** |
| 5 | モカは そっとめを あけます | **Mocha slowly opens her eyes.** |
| 6 |  | **** |
| 7 |  | **** |
| 8 |  | **** |
| 9 |  | **** |
| 10 |  | **** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- The page has ten ruled slots at a fixed pitch. Put each line where its kana was, and leave the blank slots empty.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

