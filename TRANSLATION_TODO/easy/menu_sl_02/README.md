# Clear save data?

**Done - patched into the build.** `menu/sl_02.tex` is set from `TRANSLATION_TODO/easy/menu_sl_02/sl_02_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sl_02.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 90 used, **678 spare** |
| Ink colour | `#52BDEF` |
| Where | Save screen, the delete-data prompt. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | セーブデータを クリアしますか？ | **Clear the save data?** |
| 2 | はい | **Yes** |
| 3 | いいえ | **No** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

