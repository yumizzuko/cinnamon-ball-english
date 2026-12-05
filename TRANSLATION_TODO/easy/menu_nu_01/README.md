# Colouring screen buttons

**Done - patched into the build.** `menu/nu_01.tex` is set from `TRANSLATION_TODO/easy/menu_nu_01/nu_01_translated.png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/nu_01.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 181 used, **587 spare** |
| Ink colour | `#73946B` |
| Where | The colouring screen: the clear button (top right) and the back button (bottom right). |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | クリア | **CLEAR** |
| 2 | B もどる | **B BACK** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

