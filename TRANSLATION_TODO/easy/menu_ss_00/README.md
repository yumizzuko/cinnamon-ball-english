# Free play banner

**Done - patched into the build.** `menu/ss_00.tex` is set from `TRANSLATION_TODO/easy/menu_ss_00/ss_00_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/ss_00.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 516 used, **252 spare** |
| Ink colour | `#639CC6` |
| Where | Main menu, the "free play" card (replay cleared stages). |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | フリープレイ | **FREE PLAY** |
| 2 | いちどクリアしたステージを | **Play any stage you have cleared,** |
| 3 | なんどでもあそべるよ！ | **as often as you like!** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

