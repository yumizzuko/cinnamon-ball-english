# 🩵 Cinnamoroll - Cinnamon Ball — English fan translation 🩵

An English translation of **Cinnamoroll - Cinnamon Ball: Kurukuru Sweets
Paradise** (シナモロール くるくるスイーツパラダイス), a Japan-only DS game. It is
delivered as an **xdelta patch** that you apply to your own copy of the retail
Japanese ROM.

> This repository contains **no ROM data**. You need to supply the Japanese ROM
> yourself. If you do not own a cartridge, we cannot help you obtain one.

## how to patch the game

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

## what is translated

Every screen a player reads, except the credits:

- **menus** — title prompt, main menu, story-mode bookmarks and save rows, the
  stage-select sheet, the difficulty words, the sweets album and all 100 sweet
  names, the colouring-book titles, the "coming soon" stage thumbnail, the
  pause and continue menus, pills and buttons.
- **story** — the opening and demo pages, the story pages for all ten stages
  (twelve pages in all), the stage names and the closing card (**THE END**).
- **results** — the score page, the **HI-SCORE!** banner, the items & friends
  card, the stage-clear and "got sweet!" banners.
- **stages** — all 18 rule cards, the 18 stage-start cards, the tutorial card,
  the two "help arrives" cards, the eight unlock cards, the GAME OVER card.
- **in game** — the score strip, the score popup tag (**COMP!**), the
  mini-game score card and its CLEAR label, the mic hint.

Deliberately **not** translated: the title logo stays in Japanese, and the
credits pages are still being worked on. See [STATUS.md](STATUS.md).

## building it yourself

Everything needed is in this repository — the build is reproducible from the
retail Japanese ROM, which is *not* included.

```
python tools/...        # see BUILD.txt for the exact list of steps
```

`BUILD.txt` is the full record: the tool chain, every `--set` that patches a
texture, the fonts used, why each screen was repainted the way it was, and the
hash of the resulting ROM. Read it top to bottom before changing anything —
`tools/README.md` says which script does what.

Requirements: Python 3 with Pillow, `ndspy`, and the retail ROM at the project
root. The patch step itself is `tools/nds_repack.py`.

## credits

- *Cinnamoroll - Cinnamon Ball: Kurukuru Sweets Paradise* © SANRIO / Rocket
  Company. This is a non-commercial fan translation; the game belongs to them.
- translation, redrawn art and tooling: **yumizzuko**.
- fonts: **Comic Neue** (body) and **Cherry Bomb One** (banners, mode words),
  both SIL Open Font License.
- thanks to the **ndspy** and **dsd** projects for the file format work.

## licence

MIT for the translation work and the scripts — see [LICENSE](LICENSE).
The game itself is not covered by it.
