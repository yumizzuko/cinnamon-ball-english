# status

Playable end to end in English. The only thing left is the credits sequence.

## done

| area | notes |
|---|---|
| title screen | press-start prompt translated; the **logo stays in Japanese on purpose** |
| main menu | all six buttons, the (A)/(B)/(+) pills, the new-save prompt |
| story mode | board, three save rows, word sheet, difficulty words (**EASY / NORMAL / HARD**), stage-select sheet |
| prologue / demo | both story pages retranslated by hand |
| story stages | twelve story pages across ten stages, stage-name bank, the closing card (**THE END**) |
| stages | 18 rule cards, tutorial, the two "help arrives" cards, stage start cards |
| results | score page, HI-SCORE! banner, items & friends card, stage clear, GOT SWEET!, the eight mini-game unlock cards, GAME OVER |
| in game | score strip, score popup tag, mini-game score card (**CLEAR**), mic hint, pause and continue menus |
| album | all 100 sweet names, colouring-book titles |

## left

- **credits** — `menu/st_01` … `menu/st_09` are still the retail Japanese
  staff pages. The working folder is `TRANSLATION_TODO/easy/credits/`.
- the title logo (`menu/ti_02`, `menu/st_title`) is intentionally untranslated.

## known non-issues

- Some textures are 4 bits per pixel, so they hold 16 colours. The redrawn art
  was made within that palette; if a screen ever needs a soft gradient it will
  band.
- `menu/st_title.tex` and `menu/ti_01.tex` carry the Sanrio / Rocket Company
  copyright lines in their original wording, as legal notices should.
