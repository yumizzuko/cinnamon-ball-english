# Colouring picture titles

**Done - painted and patched into the build.** `menu/nm_03.tex` is set from `translated images/colouring_titles.png`, which `tools/paint_colouring_titles.py` draws in Cherry Bomb One: white fill, 1 px `#639CC6` outline, every line centred in its 16-px row. Cherry Bomb is much wider than the retail kana, so the sheet is lettered at 9 px - the widest line, CINNAMOROLL & COLOURS, is 127 px in a 128-px column at that size and will not fit at 10.
The columns are re-centred on x 64.5 and x 191.5 because the retail kana only use the first 95 px of each column.

| | |
|---|---|
| ROM path | `menu/nm_03.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 216 used, **552 spare** |
| Ink colour | `#639CC6` |
| Where | The colouring mode, the list of the twelve pictures (one still locked). |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What is written

| cell | Japanese | English |
|---|---|---|
| L1 | シナモンとカラフル | **CINNAMOROLL & COLOURS** |
| L2 | フルーツボーイ | **FRUIT BOY** |
| L3 | ゆめのおさんぽ | **DREAM WALK** |
| L4 | おかしづくり | **SWEET MAKING** |
| L5 | あきのみかく | **AUTUMN TREATS** |
| L6 | ほうきにのって | **ON A BROOM** |
| R1 | おひるね | **NAP TIME** |
| R2 | プレゼント | **PRESENT** |
| R3 | なかよし | **GOOD FRIENDS** |
| R4 | おちびのふとん | **LITTLE ONE'S FUTON** |
| R5 | ?????? | **??????** |

## Notes

- `tools/paint_colouring_titles.py` wipes all six rows back to the page pink before it draws, so a re-run always starts from the retail sheet and the result is idempotent.
- It refuses to draw a line wider than its 128-px column, so the wording cannot grow into the other column.
- `nm_03.png` / `nm_03_x2.png` in this folder are now the painted picture as well as the one the build uses.
