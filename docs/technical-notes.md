# Technical notes

Notes collected while reverse-engineering the game's text and UI data.
Useful if you want to extend the patch.

## Image layout

- GCM/ISO, big-endian PowerPC
- DOL at `0x1EC00`, FST at `0xD8500`
- `filedata.afs` at `0x18E860` (461,066,240 bytes, 2,048 members)
- Modules (`.rel`): `enter.rel` `0x16CF20`, `formation.rel` `0x1B96E2FC`,
  `game.rel` `0x1B99A570`, `leagcup.rel` `0x1BBEE7E4`, `main.rel` `0x1BD33124`,
  `parameter.rel` `0x1BFA0AF4`, `select.rel` `0x1C1ACDA0`, `select1.rel` `0x1C2B1034`,
  `training.rel` `0x1C3384FC`, `memorycard.rel` `0x1BF329AC`

## Text encoding

- Shift-JIS (CP932), NUL-terminated, 2-byte aligned
- Capacity = the original byte length. English is 1 byte/char, Japanese 2, so
  English usually fits — but **half-width katakana** labels (e.g. `ｼｭｰﾄ精度`)
  are already compact and constrain the length.
- Half-width katakana is rendered **full-width** on screen. The byte string and
  what you see differ.
- `U+E000`–`U+E0xx` (CP932 `0xF0xx`) are in-game **button icons**; keep them.

## Duplicated strings

Almost every UI string exists in several places:

- `filedata.afs` (the big AFS archive)
- one or more `.rel` modules

Different screens read different copies. That is why patching only one copy
"does nothing". Always search the whole image and patch *every* occurrence.

## `main.rel` landmines

- Stadium names (`0x1BE675EC…`) are used as **resource keys**. Renaming them
  crashes the game on load.
- The country-name table around `0x1BE690xx` is safe *except* entries that
  already contained garbage (`?Tアイルランド`).

## Two font atlases

The game has (at least) two bitmap fonts:

| Font | Used by | Coverage |
|---|---|---|
| large | menu titles / Setup Menu | limited kanji — `陣 模 響 操 視 點 置 守` are missing |
| small | pause menu, body text | wider coverage |

## The ability panel is a texture

The 25+ ability labels are **not text**. They live in one `256×512` RGBA texture:

```
tex1_256x512_4038821a8a7db0e6_5da8a79b52266545_8.png
```

Layout (calibrated by pixel analysis):

- left column: 28 labels, pitch `12.0`, `POSITION` at `y=0`, rest from `y=35.4`
- right column: 19 special abilities, pitch `11.8`, start `y=24`, **x = 130**
- bottom block: 5 vertical labels at `x = 1 + 13*i`, `y = 421 + 13*k`

Pitfalls found the hard way:

1. The `POSITION` row is **3 lines tall** (1/2/3), so the second label starts at
   `y≈35`, not `y≈12`.
2. The right column must start at **x=130**, matching the original. Starting at
   127 bleeds 3 px into page 1's sampling rectangle and shows a column of dots.
3. A vertical dashed line between labels and values is drawn by the engine; it
   is invisible in the Japanese release only because the longer katakana labels
   cover it.

## Writing the texture back into the ISO

Not solved. Tried and failed to locate the raw texture inside the image:

- RGBA8 linear / 4×4 tiled
- IA8 / AI8 / I8
- CI8 palette (searched for runs of `0x7FFF`)
- AFS members sized exactly 256×512×4

The data is presumably in a private container or compressed with something
other than zlib/Yaz0/CRILAYLA.

## PPF format used here

`PPF30` header, 50-byte description, 1 filler byte, then blocks:

```
u64 offset (LE)
u8  length (<=255)
u8  data[length]
```

followed by 9 zero bytes.
