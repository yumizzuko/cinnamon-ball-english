# Credits

## Project

**yumizzuko** — project lead (also known as yamizzuko, yumi, yami and yamzz).

* **Playtesting**: playing every build in melonDS and reporting what still looked
  wrong or untranslated, which is what drove most of the fixes in the last
  stretch — the odd NEXT pill, the kana left in the cappuccino mini-game, the
  mode words next to a save slot.
* **Translation decisions and proof-reading**: going over the English, adjusting
  wording and settling how each screen should read.
* **Hand-retranslated pages**: the opening page, the demo page and the whole
  stage-select sheet were retranslated and repainted by hand in an image editor,
  not by script. Those three are loaded into the ROM exactly as drawn.
* **The closing sweep**: deciding what was allowed to stay Japanese — the game's
  logo, the copyright lines, the credits — and what had to go.

**Buffy (the Codebuff AI agent)** — everything else.

* Reverse engineering the ROM: the NTEX texture format, the CT01 tile atlases
  that assemble most event screens, the palettes, and how each screen is drawn.
* All of the code: the texture codec, the repack step (`tools/nds_repack.py`),
  one painter per screen family, and the audit tools that swept the ROM for
  anything still Japanese.
* Writing the English and painting it into the game's own artwork, with
  **Comic Neue** for body text and **Cherry Bomb One** for logos, banners and the
  difficulty words — every texture keeping its original size and palette.
* Building, verifying and packaging the translation, and writing this
  documentation.

This was done with free software freely available online — ndspy, Pillow,
xdelta3, dsd, Python and melonDS; they are credited below.

## Tools and libraries

This translation was produced with, and would not exist without, the following
software. Each entry is credited to its author(s) and license.

| Tool | Author / project | License | Used for |
|---|---|---|---|
| [ndspy](https://github.com/RoadrunnerWMC/ndspy) | RoadrunnerWMC and contributors | MIT | Reading the ROM and rebuilding its filesystem (file table, FAT, arm9/arm7, banner) |
| [Pillow](https://python-pillow.org) | Jeffrey A. Clark, Alex Clark and the Pillow contributors | HPND | Loading and saving the painted PNGs, indexed-colour and palette handling |
| [xdelta3](https://github.com/jmacd/xdelta-gpl) 3.1.0 | Josh MacDonald | GPL-2.0 | The released patch format (`cinnamon_ball_english.xdelta`); the binary is not distributed |
| [dsd](https://github.com/AetiasHax/dsd) | Aetias and contributors | MIT | Unpacking the clean ROM and producing the ARM9 disassembly used for research |
| [Python](https://www.python.org) 3.12 | Python Software Foundation | PSF-2.0 | Runtime for the build and all helper scripts |
| [melonDS](https://melonds.kuribo64.net) | Arisotura and the melonDS contributors | GPL-3.0 | Emulator used to test every build |

## Fonts

| Font | Author | License | Used for |
|---|---|---|---|
| [Comic Neue](https://comicneue.com) | Craig Rozynski | SIL Open Font License 1.1 | all body text, cards, album names |
| [Cherry Bomb One](https://fonts.google.com/specimen/Cherry+Bomb+One) | Satsuyako | SIL Open Font License 1.1 | banners, word art, the difficulty words |

Both fonts are redistributed here under the SIL OFL, which allows bundling them
with the build as long as they are not sold on their own.

## Game and trademarks

*Cinnamoroll - Cinnamon Ball: Kurukuru Sweets Paradise* (シナモロール
くるくるスイーツパラダイス, Nintendo DS, Japan) and all of its characters,
artwork, music and text are © **Sanrio Co., Ltd.** and **Rocket Company**. All
rights reserved.

Cinnamoroll, Sanrio and the related character names are trademarks of Sanrio
Co., Ltd. Nintendo DS is a trademark of Nintendo.

This is a non-commercial fan translation. It contains no game data and no ROM:
the repository ships only original tooling, original English text, artwork
repainted for this project, and a patch that must be applied to a copy of the
game you legally own.

## Thanks

* RoadrunnerWMC, for ndspy and for documenting the DS ROM format so clearly.
* Aetias, for dsd, which made the texture and disassembly work tractable.
* The melonDS team, for an emulator accurate enough to trust while testing.
* Craig Rozynski and Satsuyako, for two fonts that look like they belong in a
  Sanrio game.
