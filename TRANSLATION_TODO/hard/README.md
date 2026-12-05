# Buffy edits these

Tile atlases with no room to spare - repainting them has to be done in code (repaint the kana boxes only, retile with `--set-tiles`, verify the tile count and that the texture keeps its retail size). Do not hand-edit these in an image editor: a full repaint needs two to three times the atlas and that is what caused the SELECT noise bug.

| ROM texture | atlas | spare tiles | English to paint |
|---|---|---|---|
| `pinball/event/ev_st0002rule.tex` | 128 x 128 | 9 | **done** - see BUILD.txt |
| `pinball/event/ev_st0003rule.tex` | 128 x 128 | 2 | **done** - see BUILD.txt |
| `pinball/event/ev_st0004rule.tex` | 128 x 136 | 8 | **done** - see BUILD.txt |
| `pinball/event/ev_st0005rule.tex` | 128 x 128 | 3 | **done** - see BUILD.txt |
| `pinball/event/ev_st0006rule.tex` | 128 x 128 | 14 | **done** - see BUILD.txt |
| `pinball/event/ev_st0007rule.tex` | 128 x 128 | 6 | **done** - see BUILD.txt |
| `pinball/event/ev_st0008rule.tex` | 128 x 120 | 2 | **done** - see BUILD.txt |
| `pinball/event/ev_st0009rule.tex` | 128 x 128 | 5 | **done** - see BUILD.txt |
| `pinball/event/ev_st0010rule.tex` | 128 x 120 | 4 | **done** - see BUILD.txt |
| `pinball/event/ev_st0101rule.tex` | 128 x 72 | 12 | **done** - see BUILD.txt |
| `pinball/event/ev_st0102rule.tex` | 128 x 72 | 1 | **done** - see BUILD.txt |
| `pinball/event/ev_st0103rule.tex` | 128 x 96 | 11 | **done** - see BUILD.txt |
| `pinball/event/ev_st0104rule.tex` | 128 x 72 | 15 | **done** - see BUILD.txt |
| `pinball/event/ev_st0105rule.tex` | 128 x 56 | 0 | **done** - see BUILD.txt |
| `pinball/event/ev_st0106rule.tex` | 128 x 64 | 10 | **done** - see BUILD.txt |
| `pinball/event/ev_st0107rule.tex` | 128 x 64 | 0 | **done** - see BUILD.txt |
| `pinball/event/ev_st0108rule.tex` | 128 x 88 | 14 | **done** - see BUILD.txt |
| `pinball/event/ev_MultCappuccino.tex` | 128 x 88 | 10 | Cappuccino has come to help! / Join forces and beat the boss! |
| `pinball/event/ev_MultChiffon.tex` | 128 x 88 | 14 | Chiffon has come to help! / Join forces and beat the boss! |
| `pinball/event/ev_st0001rule.tex` | 128 x 128 | 10 | **done** - see BUILD.txt |
| `menu/si_00a.tex` (Rocket Company logo) | 256 x 192 | - | Rocket Company |


The seventeen start banners that pair with these cards (`pinball/event/ev_st0002start..st0010start` and `ev_st0101start..st0108start`) are done too: `tools/paint_stage_cards.py` paints "STAGE n - <name>" into the top band and keeps "START!" where it is.

Every card also has the small `A すすむ` button in the bottom right corner; that is `A NEXT` now, on the rule cards as well as the tutorial and stage-1 card.

Layout is a fixed recipe: line 1 top, the sweet row, the reward line, then the character line. Because the retail words sit in fixed boxes, each English line is painted into the box its kana occupied, in Comic Neue Bold, and the sprite icons are left exactly where they are.
