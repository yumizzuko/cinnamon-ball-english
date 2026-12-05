# Friends games card

**Done - patched into the build.** `menu/fg_00.tex` is set from `TRANSLATION_TODO/easy/menu_fg_00/fg_00_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/fg_00.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 510 used, **258 spare** |
| Ink colour | `#639CC6` |
| Where | Main menu, the big card that opens the friends mini-games. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | フレンズゲーム | **FRIENDS' GAMES** |
| 2 | フレンズたちのミニゲームであそべるよ！ | **Play mini-games with all your friends!** |

## Notes

- `easy/menu_fg_00__` is the same picture (91 pixels apart: `で` vs `を` at the end of line 2), so the same repaint goes into both.
- `menu/hm_01` already says **FRIENDS GAME** (singular, no apostrophe) on the main menu, so use that wording here as well.
- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

