# patching

## the short version

```
xdelta3 -d -s "<japanese rom>.nds" cinnamon_ball_english.xdelta cinnamon_ball_english.nds
```

With **Delta Patcher** (<https://github.com/marco-calautti/DeltaPatcher>): open
the Japanese ROM as *Original file*, `cinnamon_ball_english.xdelta` as *XDelta
patch*, press **Apply patch**.

## which ROM

It has to be the plain, decrypted Japanese release:

| | |
|---|---|
| file name | `Cinnamoroll - Cinnamon Ball - Kurukuru Sweets Paradise (Japan).nds` |
| size | `16,777,216` bytes |
| sha1 | `3272789da5f6864df7837929e8c6a69183c8c257` |

Check the hash first — on Windows, `certutil -hashfile "<rom>.nds" SHA1`.

## what the patch produces

| | |
|---|---|
| size | `16,777,216` bytes |
| internal title | `ENGLISH DEMO` |
| sha1 | `fd0613f21ebd8ec0fc700bd1140080c2ab50d4fa` |

Note that the file name does not matter to the console — only the internal
title is shown in the DS menu.

## when it goes wrong

- **`xdelta3: target window checksum mismatch` / Delta Patcher says the input
  is wrong** — you are patching a different dump (a trimmed, overdumped or
  re-encrypted copy). Get a clean decrypted dump and check the sha1 above.
- **the patch applies but the game is still Japanese** — you are probably
  booting the original file. The patched ROM is the file you named in the
  output field.
- **white screens on an emulator** — use melonDS or DeSmuME with the ROM
  untrimmed; this patch only changes graphics, so a boot failure is an
  emulator/ROM problem, not the translation.
