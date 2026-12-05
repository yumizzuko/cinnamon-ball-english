# Stage select text sheet

| | |
|---|---|
| ROM path | `menu/ss_03.tex` |
| Picture | 256 x 256 px, plain texture |
| Atlas | 1024 tiles, 448 used, **576 spare** |
| Ink colour | `#5294CE` |
| Where | The stage-select screen: the stage list, the difficulty prompt and the return-to-menu prompt. Check it on screen first - the stage names may already come from the word bank that is translated. |
| Reinjected with | `--set` (no cell bank of its own, so the picture just has to keep this size) |

# Status: done in the ROM

All nineteen stage names are painted here in the translated bank's wording (MUSIC SHOP and BEACH were the two the bank had no line for). The difficulty box and the two prompts are still the retail kana and are left for you. This is the picture in the build.

## What to write

| line | Japanese | English |
|---|---|---|
| 1 | ぼくじょう | **RANCH** |
| 2 | カプチーノのいえ | **CAPPUCCINO'S HOUSE** |
| 3 | もり | **FOREST** |
| 4 | としょかん | **LIBRARY** |
| 5 | がっきや | **MUSIC SHOP** |
| 6 | スキーじょう | **SKI RESORT** |
| 7 | マジックショップ | **MAGIC SHOP** |
| 8 | こうえん | **PARK** |
| 9 | おもちゃや | **TOY SHOP** |
| 10 | かいがん | **BEACH** |
| 11 | カプチーノゲーム | **CAPPUCCINO GAME** |
| 12 | みるくゲーム | **MILK GAME** |
| 13 | シフォンゲーム | **CHIFFON GAME** |
| 14 | エスプレッソゲーム | **ESPRESSO GAME** |
| 15 | モカゲーム | **MOCHA GAME** |
| 16 | サッカー | **FOOTBALL** |
| 17 | もぐらたたき | **WHACK-A-MOLE** |
| 18 | たからばこ | **TREASURE CHEST** |
| 19 | ?????? | **??????** |
| 20 | むずかしさをえらんでね | **Pick a difficulty** |
| 21 | かんたん | **Easy** |
| 22 | ふつう | **Normal** |
| 23 | むずかしい | **Hard** |
| 24 | メニューにもどりますか？ | **Return to the menu?** |
| 25 | はい | **Yes** |
| 26 | いいえ | **No** |

## Notes

- Keep the same line breaks as the table: the game draws this picture as it is, so a line that runs past the original one can run into the art beside it.
- Comic Neue Bold at the same cap height as the kana is the closest match; the ink colour above is the one to use.
- Save over `<name>.png` in this folder, then tell me and I will patch and verify it.

