# Story page - stage 10, finale

**Done - patched into the build.** `menu/sp_st10_22_txt0.tex` is set from `TRANSLATION_TODO/easy/story_10_st10_22/sp_st10_22_txt0 (2).png`, and the texture in `cinnamon_ball_english.nds` decodes back to that picture.

| | |
|---|---|
| ROM path | `menu/sp_st10_22_txt0.tex` |
| Picture | 256 x 192 px, plain texture |
| Atlas | 768 tiles, 341 used, **427 spare** |
| Ink colour | `#846BE7` |
| Where | Story mode, between stages. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | みなみのしまに モカを しょうたいした | **Cinnamoroll and his friends had invited** |
| 2 | シナモンと フレンズ | **Mocha to the southern island.** |
| 3 |  | **** |
| 4 | すてきな えんそうを かなでて | **Playing a lovely tune** |
| 5 | おおきなケーキを かかえながら | **and carrying a big cake,** |
| 6 | みんなは いいました | **they all said together:** |
| 7 |  | **** |
| 8 | 「おたんじょうび おめでとう モカ！」 | **"Happy birthday, Mocha!"** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- The page has ten ruled slots at a fixed pitch. Put each line where its kana was, and leave the blank slots empty.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

