# Save data cannot be read

**Done - patched into the build.** `menu/sl_00.tex` is set from `TRANSLATION_TODO/easy/menu_sl_00/sl_00_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sl_00.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 149 used, **619 spare** |
| Ink colour | `#639CC6` |
| Where | Save screen, when the card cannot be read at boot. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | セーブデータを よみこめません | **Couldn't load the save data.** |
| 2 | でんげんを きって カードを さしなおしてから | **Turn the power off, put the game card back in,** |
| 3 | もういちど きどうしてください | **then start the game again.** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

