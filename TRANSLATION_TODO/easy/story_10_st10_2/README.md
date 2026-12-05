# Story page - stage 10, last page

**Done - patched into the build.** `menu/sp_st10_2_txt0.tex` is set from `TRANSLATION_TODO/easy/story_10_st10_2/sp_st10_2_txt0 (2).png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sp_st10_2_txt0.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 130 used, **638 spare** |
| Ink colour | `#846BE7` |
| Where | Story mode, between stages. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | すると めのまえには | **And there, right in front of her,** |
| 2 | フレンズの みんなが いました | **were all of her friends.** |
| 3 |  | **** |
| 4 |  | **** |
| 5 |  | **** |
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

