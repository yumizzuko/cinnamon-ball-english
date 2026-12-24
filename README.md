# 🍪 Cinnamoroll - Cinnamon Ball: Kurukuru Sweets Paradise / シナモロール くるくるスイーツパラダイス — English fan translation 🍪

an English translation of **Cinnamoroll - Cinnamon Ball: Kurukuru Sweets
Paradise** (シナモロール くるくるスイーツパラダイス), a Japan-only DS game. it is
delivered as an **xdelta patch** that you apply to your own copy of the retail
Japanese ROM ! ˚ ༘ ೀ⋆🍪｡˚

> This repository contains **no ROM data**. You need to supply the Japanese ROM
> yourself. If you do not own a cartridge, we cannot help you obtain one.

## how to patch the game 🍪

```
cinnamon_ball_english.xdelta     xdelta3 patch (494 KB)
```

1. get the Japanese ROM:
   - name: `Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds`
   - size: `16,777,216` bytes
   - format: **decrypted**
   - sha1: `3272789da5f6864df7837929e8c6a69183c8c257`
2. apply the patch. The easiest way is **Delta Patcher**, a free GUI with
   xdelta3 built in (<https://github.com/marco-calautti/DeltaPatcher>): choose
   the Japanese ROM as *Original file*, `cinnamon_ball_english.xdelta` as
   *XDelta patch*, pick an output name and press **Apply patch**.

   from a terminal, with `xdelta3`
   (<https://github.com/jmacd/xdelta-gpl/releases>) it is one line:

   ```
   xdelta3 -d -s "Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds" cinnamon_ball_english.xdelta cinnamon_ball_english.nds
   ```

3. the result is `16,777,216` bytes with the internal title **ENGLISH DEMO**
   and sha1 `fd0613f21ebd8ec0fc700bd1140080c2ab50d4fa`. If the sizes match but
   the game still shows Japanese, the patch did not apply — see
   [PATCHING.md](PATCHING.md).

## what is translated 🍪

every screen a player reads, except the credits:

| Area | State |
|---|---|
| **menus** — title prompt, main menu, story-mode bookmarks and save rows, the stage-select sheet, the difficulty words, the sweets album and all 100 sweet names, the colouring-book titles, the "coming soon" stage thumbnail, the pause and continue menus, pills and buttons. | translated |
| **story** — the opening and demo pages, the story pages for all ten stages (twelve pages in all), the stage names and the closing card (**THE END**). | translated |
| **results** — the score page, the **HI-SCORE!** banner, the items & friends card, the stage-clear and "got sweet!" banners. | translated |
| **in game** — the score strip, the score popup tag (**COMP!**), the mini-game score card and its CLEAR label, the mic hint. | translated |
| and probably other stuff | _still gotta figure it out_ |

deliberately **not** translated: the title logo stays in Japanese, and the
credits pages are still being worked on. see [STATUS.md](STATUS.md).

## what isn't translated yet / known bugs (that i know of) 🍪

| Area | State |
|---|---|
| credits at the end of the game | in progress |

## what remains and will remain unchanged 🍪

some things are left Japanese on purpose — they are not bugs and they will not
change in later releases:

| Item | Why it stays |
|---|---|
| voice clips, music and sound effects | all audio is untouched: the Japanese voice clips, the background music and every jingle stay exactly as shipped |
| the logo of the game | i just think its cuter that way lol |

## help review the English ! 🍪

this translation has not been checked by a native speaker, and it is **greatly
encouraged** that a native or genuinely skilled Japanese speaker reads back
through it. if a line sounds off, choppy or just unlike something a person
would say, please open an issue or a pull request — both accuracy and the way
the English reads are fair game, and the build verifies that a replacement still
fits its box before it can be merged ! ໒꒰ྀིᵔ ᵕ ᵔ ꒱ྀི১

## where the translation comes from 🍪

the Japanese was read straight off the game's own artwork — this game stores no
text strings at all, every menu word, card and story page is a picture — and
translated by the AI agent from its own knowledge of Japanese. no
machine-translation service, no pre-existing fan translation and no script dump
from elsewhere was used, and no online dictionary was queried while writing it:
the readings come from the model's trained language knowledge, with the game's
own context (who is speaking, which screen, which kana are used) settling the
ambiguous cases.

that is also why the review call above matters. afterwards **I (yumizzuko)** went over
the English: proof-reading, adjusting wording, repairing syntax and smoothing
lines that read stiffly before they went into the build 🧸ྀི

## building it yourself 🍪

everything needed is in this repository — the build is reproducible from the
retail Japanese ROM, which is *not* included.

```bash
pip install pillow ndspy
awk '/^  python tools\//{print} /^      --set/{print}' BUILD.txt | sed 's/^  //' | bash
```

the first line installs the two libraries; the second replays `BUILD.txt` —
every painting step, then the one `tools/nds_repack.py` call that writes each
finished texture back into the ROM. it prints the original and the new sha256
at the end, and the expected result is
`033dbf9d9386ad0554f7a48f234fac44e3c6cb7fefe3d91394ce0adee170e10c`.

`BUILD.txt` is the full record: the tool chain, every `--set` that patches a
texture, the fonts used, why each screen was repainted the way it was, and the
hash of the resulting ROM. Read it top to bottom before changing anything —
`tools/README.md` says which script does what.

Requirements: Python 3 with Pillow, `ndspy`, and the retail ROM at the project
root. The patch step itself is `tools/nds_repack.py`.

Before you push a change to GitHub, run the privacy check:
`python tools/check_private.py` — see [CHECK.md](CHECK.md).

## credits 🍪

**yumizzuko (me)** — also known as yamizzuko, yumi, yami and yamzz — project lead: playtesting in melonDS and reporting every screen that still looked wrong,
translation decisions and proof-reading (wording, syntax and a smoother read), and
the opening, demo and stage-select pages, retranslated and repainted by hand in
an image editor. every other label, banner, card and button was painted into the
game's pictures by the build.

**Buffy, the Codebuff AI agent** — everything else: the reverse engineering, all
of the code, the English text, the build and this documentation, written with
free tools available online.

the build stands on other people's work — ndspy, Pillow, xdelta3, dsd, Python,
melonDS and the two fonts are credited with their authors and licenses in
[`CREDITS.md`](CREDITS.md), together with the game's copyright notice.

- *Cinnamoroll - Cinnamon Ball: Kurukuru Sweets Paradise* © SANRIO / Rocket
  Company. This is a non-commercial fan translation; the game belongs to them.
- translation, redrawn art and tooling: **yumizzuko**.
- fonts: **Comic Neue** (body) and **Cherry Bomb One** (banners, mode words),
  both SIL Open Font License.

## licence 🍪

Fan translation, non-commercial, no ROM included. MIT for the translation work and the scripts — see [LICENSE](LICENSE).
the game itself is not covered by it.

⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣰⣟⡿⢷⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣠⣤⣤⣤⣀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣦⡀⠀⠀⠀⠀⢀⣤⣴⠶⠞⠛⠛⠛⠛⠛⢻⡷⠚⢿⣿⣿⡟⠻⢷⣶⣤⣤⣤⣤⣤⣤⣶⠶⠟⠛⠋⠉⠉⠀⠈⠙⢿⣆⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢰⣟⢿⣿⣦⣤⣴⣾⡫⠓⠀⠀⠀⠀⠀⠀⠀⠀⠈⠻⣦⣴⡟⢻⡟⢷⣄⣾⠇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢿⡇
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⡼⠟⣻⣿⢿⣓⠀⣸⠇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⢋⣇⣈⣷⣦⡿⠅⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⡇
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣤⣾⢿⣆⣴⡿⣿⠀⣿⠿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣴⣿⡍⠉⠉⠋⢻⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣿⠃
⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣤⡾⠟⠋⠀⠀⠛⠟⣼⣯⣴⡿⣀⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢿⣿⡇⠀⠀⠀⠀⣿⣧⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣠⣴⡾⠟⠁⠀
⠀⠀⣠⣤⣶⠶⠶⠿⠛⠋⠁⠀⠀⠀⠀⠀⠀⣸⠏⠃⠀⠐⣿⣿⡇⠀⠀⢰⣄⣀⣤⣴⡿⠀⠀⠀⠈⠉⠈⠀⠀⠀⠀⣸⡇⠉⠙⠛⠻⠷⠶⠶⠶⠿⠛⠛⠋⠉⠁⠀⠀⠀⠀
⢠⡾⠋⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⠀⠀⠀⠀⠛⠛⠁⠀⠀⠀⠈⢷⡀⢸⡇⠀⠀⠀⠀⠀⠀⠀⠀⣀⣴⡟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⢾⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣿⣆⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠳⠿⠀⠀⠀⢀⣀⣠⣤⣶⠾⠟⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠘⣷⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣴⠟⠋⠈⠻⣶⣄⣀⣀⣀⣀⣀⣀⣀⣠⣤⣤⣴⠶⠶⠟⡛⠛⢿⣏⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠘⢿⣦⣄⡀⠀⠀⢀⣀⣤⣶⠿⠋⠁⠀⠀⠀⠀⠀⠉⠉⠛⢻⡿⠋⠉⠉⣽⡁⠀⠀⠀⠀⣴⡇⠀⠀⢿⣆⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠈⠙⠛⠛⠛⠛⠋⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⠃⠀⠀⠀⢹⣧⠀⠀⠀⢠⣿⠀⠀⢀⡘⣿⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣤⡾⠶⣦⣼⡏⠀⢿⣷⣄⣸⡟⠀⠀⠀⠈⢿⣦⣴⠿⠃⢹⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⡲⡄⠀⢹⡇⠄⠀⠈⠉⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣸⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠛⠿⠟⠛⣷⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠁⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢿⣄⣸⣶⣤⣤⣄⣀⣀⣀⣀⣤⣴⡾⠃⢠⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠻⠟⠃⠀⠈⠉⠉⠉⠉⠀⠈⠛⠿⠛⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀
