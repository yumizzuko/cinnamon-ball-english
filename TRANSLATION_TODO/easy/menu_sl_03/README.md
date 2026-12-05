# Clear save data warning

**Done - patched into the build.** `menu/sl_03.tex` is set from `TRANSLATION_TODO/easy/menu_sl_03/sl_03_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sl_03.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 199 used, **569 spare** |
| Ink colour | `#52BDEF` |
| Where | Save screen, the second delete-data prompt (cannot be undone). |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | いちどクリアしたセーブデータは | **Once save data is cleared** |
| 2 | もとにもどすことが できません | **it cannot be brought back.** |
| 3 | ほんとうに クリアしますか？ | **Really clear it?** |
| 4 | はい | **Yes** |
| 5 | いいえ | **No** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

