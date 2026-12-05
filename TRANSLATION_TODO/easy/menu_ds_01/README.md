# Bookmark select

**Done - already patched into the build.** `menu/ds_01.tex` is set from `translated images/02_bookmark_rows.png`; the art in the ROM reads "Choose a save" and "Save 1 / 2 / 3", so nothing here is left to do.

| | |
|---|---|
| ROM path | `menu/ds_01.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 219 used, **549 spare** |
| Ink colour | `#639CC6` |
| Where | The save-slot screen, where you pick which bookmark to save into. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | しおりをえらんでね | **Choose a save** |
| 2 | しおり1 | **Bookmark 1** |
| 3 | しおり2 | **Bookmark 2** |
| 4 | しおり3 | **Bookmark 3** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

