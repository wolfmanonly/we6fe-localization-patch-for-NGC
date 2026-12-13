# WE6FE Chinese Localization Patch (GameCube)

[![简体中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-blue)](README.md) [![English](https://img.shields.io/badge/lang-English-lightgrey)](README.en.md)

> *World Soccer Winning Eleven 6 Final Evolution* (GW6JEM) — Simplified Chinese patch
> Repository: `we6fe-localization-patch-for-NGC`

---

## If you want an English version

Please **use @migueljerico's English patch** — it is complete and well made:

**https://github.com/migueljerico/we6fe-english**

This repository originally started as an attempt at an English localization, but once that
patch was published there was no reason to duplicate the work. **The English localization is
finished; we recommend his patch.**

## What this repository actually is

A **Simplified Chinese** localization patch for WE6FE, built on top of the English patch:

```
Clean Japanese ISO
  → English patch (migueljerico)
  → English-patched ISO
  → WE6FE_zh_CN_v0.2.ppf (this repository)
  → Chinese ISO
```

The patch itself is in the repository root: `WE6FE_zh_CN_v0.2.ppf` (PPF 3.0).

> The patch contains only our own changes. The English patch is **not** redistributed here —
> download it from its author's repository.

## How to apply

1. Obtain a clean Japanese ISO and apply the English patch
   (result MD5 `C074DC1306825C1DBDD83C012745FB3E`)
2. Apply `WE6FE_zh_CN_v0.2.ppf` with [ppf-o-matic3](https://www.romhacking.net/utilities/354/)
   (result MD5 `9F7EC6B65E0C3E213DE67E13CC58A32D`)
3. Run in Dolphin 5.0+ (2609b recommended)

## A note on quality

This is my first localization project. I have **no romhacking or translation background**, and
the work was done with heavy AI assistance. Expect mistakes: awkward wording, missed lines,
inconsistent glyph weight, layout glitches. Feedback is very welcome — please open an Issue.

## How the Chinese localization works (short version)

WE6FE stores its UI text as Shift-JIS strings and its glyphs in five compressed font resources
inside `filedata.afs`:

| Font | Size | Used by |
|---|---|---|
| #16213 | 20×20 | Prompts, save/load, memory-card messages |
| #16227 | 20×20 | Player names — **never modified** |
| #16231 | 16×16 | Formation edit, team menu |
| #16232 | 14×12 | Values, help text |
| #16233 | 20×20 | Main menu, match settings, edit menu |

Each font is a zlib-compressed blob: a header, a table of 16-byte entries
(`u16BE` Shift-JIS code + `u32BE` glyph offset), and one zlib stream per glyph.

The workflow is:

1. Decompress a font, find the glyph slot, measure the space to the next glyph offset
2. Draw the Chinese glyph (Microsoft YaHei Bold), binarize, zlib-compress, and write it in-place
   if it fits
3. Prefer native Japanese kanji already present in the font (e.g. 陣型, 更換, 編集);
   only draw new glyphs when the character is missing
4. Allocate new glyphs only in the hiragana block, never in katakana (player names) or
   full-width alphanumerics (button icons)
5. Replace text only when the whole string exactly equals the English original, and pad the
   slot with spaces so no English tail remains

The ability-value panel is a pre-baked texture (C4 256×512, four copies inside the image).
All four were replaced with a Chinese version **embedded directly in the ISO** — no external
texture pack is needed.

Detailed notes (Chinese) are in `汉化流程.md`, `工作日志.md` and `docs/`.

## Repository layout

| Path | Contents |
|---|---|
| `WE6FE_zh_CN_v0.2.ppf` | Chinese patch (apply over the English-patched ISO) |
| `zh_screens/` | Screenshots of the Chinese build |
| `README.md` | Main documentation (Chinese) |
| `CHANGELOG.md` | Change log |
| `NOTICE.md` | Copyright and credits |
| `docs/` | Technical and localization notes |
| `tools/` | Helper scripts (ISO, PPF, texture, string tables) |
| `汉化流程.md`, `工作日志.md` | Workflow and development log |
| `字库表.md`, `*.csv` | Font inventory and glyph usage data |

## Credits

- **@migueljerico** — author of the English patch. This Chinese localization builds entirely on
  his work: text offsets, font analysis and UI resource layout all come from it. Without his
  patch there would be no Chinese version.
- **ADONF** — early tools and documentation
- **JSR / Lorenzolamas / team EXPERiENCE** — testing and support
- **Dolphin Emulator team** — runtime and debugging environment

## Disclaimer

For learning and technical exchange only. Not for commercial use.
The game is copyright KONAMI — please own a legal copy.
Test build: missing text and layout glitches are expected; use your own saves at your own risk.
