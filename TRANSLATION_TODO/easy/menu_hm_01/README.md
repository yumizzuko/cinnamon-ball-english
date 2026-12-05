# Main menu buttons

**Done - already patched into the build.** `menu/hm_01.tex` is set from `build/buttons_fixed/04_buttons.png`; the six buttons read STORY MODE, FRIENDS GAME, FUN COLORING, SWEETS ALBUM, HIGH SCORES and FREE PLAY in both the normal and the greyed-out state.

| | |
|---|---|
| ROM path | `menu/hm_01.tex` |
| Picture | 256 x 256 px, plain texture |
| Atlas | 1024 tiles, 796 used, **228 spare** |
| Ink colour | `#9C9C9C` |
| Where | The whole main-menu art - every button, normal and greyed out. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | ストーリーモード | **STORY MODE** |
| 2 | フレンズゲーム | **FRIENDS GAME** |
| 3 | たのしいぬりえ | **FUN COLORING** |
| 4 | スイーツアルバム | **SWEETS ALBUM** |
| 5 | ハイスコアブック | **HIGH SCORES** |
| 6 | フリープレイ | **FREE PLAY** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

