# Save data is corrupted

**Done - patched into the build.** `menu/sl_01.tex` is set from `TRANSLATION_TODO/easy/menu_sl_01/sl_01_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sl_01.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 101 used, **667 spare** |
| Ink colour | `#639CC6` |
| Where | Save screen, when the save file is damaged. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | セーブデータが こわれています | **The save data is corrupted.** |
| 2 | ざんねんですが はじめから やりなおしです | **Sorry - you will have to start again from the beginning.** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

