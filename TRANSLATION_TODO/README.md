# What is still in Japanese

Scanned every texture in the retail ROM (542 of them) and pulled out the ones that still carry Japanese art. Nothing in the build has been changed for this - it is a to-do list.

The **spare tiles** column is how much room the atlas has left after the retail art: a plain picture has no limit, but a tile atlas needs the new art to fit inside `capacity`. That number is what decides whether a screen is easy.

## The sweets album names - done

The hundred sweet names the SWEETS ALBUM shows are not plain pages but a set of
256x80 plates, `menu/sa_si001` .. `menu/sa_si100`, each with the name painted on
a pink band. They are translated and patched into the build; the finished plates
and the full name list are in `sweets_album_names/`.

## Easy - yours to edit

Plain 256x192 pages with hundreds of spare tiles: open the PNG in any editor, paint over the kana, save. Each has its own folder under `easy/` with the picture and a README holding the context and the English to write.

**All of the pictures in the table below are lettered and patched into the build** - 27 pages, taken from the `*_translated.png` / `(2).png` file in each folder. The two exceptions are `easy/menu_ti_01` (the copyright line) and the `easy/credits` pages, which have no finished picture yet.

| folder | ROM texture | atlas | spare tiles | what |
|---|---|---|---|---|
| `easy/menu_fg_00` | `menu/fg_00.tex` | 256 x 192 | 258 | Friends games card |
| `easy/menu_ss_00` | `menu/ss_00.tex` | 256 x 192 | 252 | Free play banner |
| `easy/menu_nu_01` | `menu/nu_01.tex` | 256 x 192 | 587 | Colouring screen buttons |
| `easy/menu_nu_03` | `menu/nu_03.tex` | 256 x 192 | 634 | Clear the colours? |
| `easy/menu_sa_00` | `menu/sa_00.tex` | 256 x 192 | 314 | Sweets album banner |
| `easy/menu_sl_00` | `menu/sl_00.tex` | 256 x 192 | 619 | Save data cannot be read |
| `easy/menu_sl_01` | `menu/sl_01.tex` | 256 x 192 | 667 | Save data is corrupted |
| `easy/menu_sl_02` | `menu/sl_02.tex` | 256 x 192 | 678 | Clear save data? |
| `easy/menu_sl_03` | `menu/sl_03.tex` | 256 x 192 | 569 | Clear save data warning |
| `easy/menu_sl_04` | `menu/sl_04.tex` | 256 x 192 | 714 | Save data cleared |
| `easy/menu_ss_03` | `menu/ss_03.tex` | 256 x 256 | 576 | Stage select text sheet |
| `easy/menu_st_10` | `menu/st_10.tex` | 256 x 192 | 710 | Rocket Company wordmark |
| `easy/menu_fg_00__` | `menu/fg_00__.tex` | 256 x 192 | 258 | Friends games card (greyed out) |
| `easy/menu_nm_00` | `menu/nm_00.tex` | 256 x 192 | 249 | Colouring card |
| `easy/menu_hm_01` | `menu/hm_01.tex` | 256 x 256 | 228 | Main menu buttons |
| `easy/menu_hb_00` | `menu/hb_00.tex` | 256 x 192 | 322 | High score book heading |
| `easy/menu_hb_01` | `menu/hb_01.tex` | 256 x 192 | 429 | Story replay panel |
| `easy/menu_ds_01` | `menu/ds_01.tex` | 256 x 192 | 549 | Bookmark select |
| `easy/menu_nm_03` | `menu/nm_03.tex` | 256 x 192 | 552 | Colouring picture titles |
| `easy/menu_ti_01` | `menu/ti_01.tex` | 256 x 192 | 111 | Title credits |
| `easy/story_01_st01` | `menu/sp_st01_txt0.tex` | 256 x 192 | 355 | Story page - stage 1 (Ranch) |
| `easy/story_02_st02` | `menu/sp_st02_txt0.tex` | 256 x 192 | 432 | Story page - stage 2 (School) |
| `easy/story_03_st03` | `menu/sp_st03_txt0.tex` | 256 x 192 | 388 | Story page - stage 3 (Ski resort) |
| `easy/story_04_st04` | `menu/sp_st04_txt0.tex` | 256 x 192 | 385 | Story page - stage 4 (Magic shop) |
| `easy/story_05_st05` | `menu/sp_st05_txt0.tex` | 256 x 192 | 353 | Story page - stage 5 (Park) |
| `easy/story_06_st06` | `menu/sp_st06_txt0.tex` | 256 x 192 | 351 | Story page - stage 6 (Toy shop) |
| `easy/story_07_st07` | `menu/sp_st07_txt0.tex` | 256 x 192 | 397 | Story page - stage 7 (Faraway land) |
| `easy/story_08_st08` | `menu/sp_st08_txt0.tex` | 256 x 192 | 377 | Story page - stage 8 |
| `easy/story_09_st09` | `menu/sp_st09_txt0.tex` | 256 x 192 | 369 | Story page - stage 9 |
| `easy/story_10_st10_1` | `menu/sp_st10_1_txt0.tex` | 256 x 192 | 496 | Story page - stage 10, part 1 |
| `easy/story_10_st10_22` | `menu/sp_st10_22_txt0.tex` | 256 x 192 | 427 | Story page - stage 10, finale |
| `easy/story_10_st10_2` | `menu/sp_st10_2_txt0.tex` | 256 x 192 | 638 | Story page - stage 10, last page |

The credits pages (`menu/st_00` .. `menu/st_09`) and the "The End" page (`menu/st_oshimai`) are plain and easy too, but the job there is romanising names rather than translating sentences. They are collected in `easy/credits`.

## Hard - I will edit these

These are tile atlases with almost nothing spare (0 to 15 tiles free). Repainting them needs the same text-only route I used for the stage-1 rule card: repaint just the kana boxes on the retail picture, then `--set-tiles`, with a check that the result still fits the atlas. **I will do these.** They are listed in `hard/README.md`.

| ROM texture | atlas | spare tiles | English to paint |
|---|---|---|---|
| `pinball/event/ev_st0002rule.tex` | 128 x 128 | 9 | Aim for the stars / and grab the sweets! / Reach Cappuccino to clear the stage. |
| `pinball/event/ev_st0003rule.tex` | 128 x 128 | 2 | Aim for the stars / and grab the sweets! / Get the strawberry to clear the stage. |
| `pinball/event/ev_st0004rule.tex` | 128 x 136 | 8 | Aim for the stars / and grab the sweets! / Reach Espresso to clear the stage. |
| `pinball/event/ev_st0005rule.tex` | 128 x 128 | 3 | Aim for the stars / and grab the sweets! / Get the guitar to clear the stage. |
| `pinball/event/ev_st0006rule.tex` | 128 x 128 | 14 | Aim for the stars / and grab the sweets! / Reach Chiffon to clear the stage. |
| `pinball/event/ev_st0007rule.tex` | 128 x 128 | 6 | Aim for the stars / and grab the sweets! / Get the pointy hat to clear the stage. |
| `pinball/event/ev_st0008rule.tex` | 128 x 120 | 2 | Aim for the stars / and grab the sweets! / Reach Milk to clear the stage. |
| `pinball/event/ev_st0009rule.tex` | 128 x 128 | 5 | Aim for the stars / and grab the sweets! / Get the present to clear the stage. |
| `pinball/event/ev_st0010rule.tex` | 128 x 120 | 4 | Aim for the stars / and grab the sweets! / Reach Mocha to clear the stage. |
| `pinball/event/ev_st0101rule.tex` | 128 x 72 | 12 | Before time runs out, / get onto every teacup! |
| `pinball/event/ev_st0102rule.tex` | 128 x 72 | 1 | Before time runs out, / pick the fruit from every tree! |
| `pinball/event/ev_st0103rule.tex` | 128 x 96 | 11 | Before time runs out, / find Chiffon hiding in the clouds! |
| `pinball/event/ev_st0104rule.tex` | 128 x 72 | 15 | Before time runs out, / tidy up all the toys! |
| `pinball/event/ev_st0105rule.tex` | 128 x 56 | 0 | Before time runs out, / head for the goal! |
| `pinball/event/ev_st0106rule.tex` | 128 x 64 | 10 | Before time runs out, / score 3 goals! |
| `pinball/event/ev_st0107rule.tex` | 128 x 64 | 0 | Before time runs out, / hit 20 moles! |
| `pinball/event/ev_st0108rule.tex` | 128 x 88 | 14 | Before time runs out, / open the treasure chests! |
| `pinball/event/ev_MultCappuccino.tex` | 128 x 88 | 10 | Cappuccino has come to help! / Join forces and beat the boss! |
| `pinball/event/ev_MultChiffon.tex` | 128 x 88 | 14 | Chiffon has come to help! / Join forces and beat the boss! |
| `menu/si_00a.tex` | 256 x 192 | - | Rocket Company |

`menu/si_00a` is the red Rocket Company logo - redrawing a logo is closer to art than to lettering, so it sits with the hard ones.

## Found by the loosened scan

The first pass only flagged rows of five or more glyphs, so a one- or two-word label had nothing to match. Rerunning the detector with rows of two, blobs down to five pixels tall and a one-pixel height tolerance turned up the menu cards and the short labels below. Every one was checked against the art, and they are all plain pictures, so they are in `easy/` with their wording like the rest.

| folder | ROM texture | atlas | spare tiles | what |
|---|---|---|---|---|
| `easy/menu_fg_00` | `menu/fg_00.tex` | 256 x 192 | 258 | Friends games card |
| `easy/menu_fg_00__` | `menu/fg_00__.tex` | 256 x 192 | 258 | Friends games card (greyed out) |
| `easy/menu_nm_00` | `menu/nm_00.tex` | 256 x 192 | 249 | Colouring card |
| `easy/menu_hm_01` | `menu/hm_01.tex` | 256 x 256 | 228 | Main menu buttons |
| `easy/menu_hb_00` | `menu/hb_00.tex` | 256 x 192 | 322 | High score book heading |
| `easy/menu_hb_01` | `menu/hb_01.tex` | 256 x 192 | 429 | Story replay panel |
| `easy/menu_ds_01` | `menu/ds_01.tex` | 256 x 192 | 549 | Bookmark select |
| `easy/menu_nm_03` | `menu/nm_03.tex` | 256 x 192 | 552 | Colouring picture titles |
| `easy/credits` | `menu/st_00` .. `st_09`, `st_oshimai` | 256 x 192 each | 621-692 | credits pages and THE END |

**Already done:** `menu/nm_03` (the colouring-picture titles) is painted in Cherry Bomb One and patched in the build.
`menu/hm_01` (the six main-menu buttons) is patched in the build from `build/buttons_fixed/04_buttons.png` and reads STORY MODE, FRIENDS GAME, FUN COLORING, SWEETS ALBUM, HIGH SCORES and FREE PLAY, normal and greyed out.
`menu/ds_01` is patched in the build (`BUILD.txt` sets it from `translated images/02_bookmark_rows.png`), so there is nothing left to paint there.

`menu/fg_00` and `menu/fg_00__` are one picture, not two: the greyed copy differs by 91 pixels - only the last kana of line 2 (`で` in `fg_00`, `を` in `fg_00__`). The same repaint is needed for both.

`menu/hm_00` was on the earlier list and is not text after all - it is a seven-tile pink tile pattern - so it is dropped. The friends-games card it was standing in for is `menu/fg_00`. What the loosened pass could still miss: a label whose glyphs touch each other merges into one blob and reads as art, so the only certain check left is the emulator.

## Not Japanese, for the record

`menu/ds_02`, `menu/hb_02`, `menu/sa_01o` are the digit/symbol strips; `menu/si_01`, `menu/si_02` are the Sanrio and Delta Arts logos; `pinball/sweets/*`, `pinball/obj/*`, `pinball/score/score_sw*` and `pinball/enemy/*` are sprites with no words on them; `pinball/stage/st0105bg1a` already says GOAL.

