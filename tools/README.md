# tools/

Everything that builds `cinnamon_ball_english.nds` lives here, plus the helpers that were
run by hand while the patch was made. **Only the "build steps" below are part of
a rebuild** — the exact list is in `../BUILD.txt`, and a script that is missing
from that list is not run automatically.

## Build steps (run by `BUILD.txt`, in this order)

| script | what it writes |
|---|---|
| `fix_pills.py` | `build/pills_fixed/*` — the (B)/(A)/(+) menu pills |
| `fix_buttons.py` | `build/buttons_fixed/04_buttons.png` — the six menu buttons |
| `fix_word_atlas.py` | `build/word_atlas/04_word_atlas.png` — word sheet, difficulty box, mode values |
| `paint_stage_names.py` | `translated images/story mode/screens/10_stage_names.png` |
| `paint_sweet_names.py` | `build/sweet_names/*` — the 100 sweet names on the album |
| `paint_sweets_get.py` | `translated images/story mode/screens/04_sweets_get.png` |
| `paint_stage_clear.py` | `translated images/story mode/screens/05_stage_clear.png` |
| `paint_unlock_messages.py` | `translated images/story mode/screens/09_unlock_messages.png` |
| `paint_pause_menu.py` | `build/pause/pausemenu.png` |
| `paint_story_cards.py` | `build/story_cards/*` — plus `mask_of`/`rim`, used by the stage cards |
| `paint_stage_cards.py` | `build/stage_cards/*` — the 18 rule cards |
| `paint_mult_cards.py` | `build/story_cards/ev_Mult*.png` — the two "help arrives" cards |
| `paint_event_cards.py` | `build/event_cards/*` — GAME OVER, the 8 unlock cards, SCORE |
| `paint_last_text.py` | `build/words/{st_oshimai,popupscore}.png` |
| `paint_score_label.py` | `build/hud/score.png` |
| `paint_highscore.py` | `build/words/re_highscore.png` |
| `paint_coming_soon.py` | `build/words/nm_thumb99.png` — plus `fit_mask`, used by `paint_nu_obj.py` |
| `paint_nu_obj.py` | `build/words/nu_obj.png` — the pressed pills (linear texture) |
| `paint_minigame_clear.py` | `build/words/minigamescore.png` |
| `paint_colouring_titles.py` | `translated images/colouring_titles.png` |
| `paint_blow_hint.py` | `translated images/story mode/screens/11_blow_hint.png` |
| `nds_repack.py` | the ROM itself: applies every `--set` / `--set-tiles` / `--set-linear` |

## Libraries (imported, never run directly)

`ntex_codec.py` (NTEX decode/encode), `ctb_codec.py` (CT01 cell banks),
`pill_label.py` (paints the word inside retail pills), `lettering.py` (text
fitting and keylines), `nds_repack.py` (also a library — three tools import it).

## One-off helpers — kept, but not part of a rebuild

Each of these has a `# STATUS:` line at the top of the file saying the same.

| script | why it is still here |
|---|---|
| `paint_title_logo.py` | Produces an English version of the title logo (CINNAMON BALL / SWEETS PARADISE). **Not in the build** — the logo is deliberately left in Japanese. Kept in case that decision ever changes. |
| `extract_story_screens.py` | The one-off that pulled the story-mode screens out as editable PNGs into `translated images/story mode/screens/`. |
| `make_translation_todo.py` | Rebuilds `TRANSLATION_TODO/`. **Do not run it now** — it would overwrite the hand-edited folders, including `credits/`. |
| `rename_first_stage.py` | One-off: repainted the first stage name to "Ranch" so the word sheet and the stage sheet agree. |
| `ntex_dump.py`, `ntex_encode.py` | CLI front ends for the codec: decode one `.tex` to PNG, encode one PNG back. The quickest way to inspect a single texture. |
| `ntex_selftest.py` | Round-trip test for the codec. Needs a texture dump in `dsd_extracted/files/`, which is no longer kept; it exits with a message saying so. |

## Audit tools — run by hand when sweeping the ROM again

`scan_japanese.py`, `audit_untouched.py`, `audit_kana.py`, `audit_sheet.py`.
Together they do what the last sweep did: list textures identical to retail,
search the whole ROM for Shift-JIS kana, and render named textures into contact
sheets for eyeballing.

## Before you push — privacy check

`check_private.py` scans the files tracked by git and the whole git history for
private paths, email addresses, keys or tokens, and game files. Run it before
every push:

```bash
python tools/check_private.py
```

It prints `OK` when the repository is clean, and exits with code 1 when it finds
something. See `../CHECK.md` for the short guide.

## Removed

| script | why |
|---|---|
| `paint_stage_select.py` | It painted the stage names onto the stage-select sheet. `menu/ss_03.tex` is now hand-translated in full, so the step was dropped from the build and the script had no other caller. |
| `cbt_codec.py` | A research module for the `menu/ne_*.cbt` graphic banks. Nothing imported it, and those sheets were handled through other paths. |
| `ntex2png.py`, `nds_tex_converter.py` | Early converters, superseded by `ntex_codec.py` + `ntex_dump.py`. |
| `probe_ne.py`, `probe_ne_pills.py` | Throwaway probes from one investigation. |
