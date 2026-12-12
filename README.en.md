# WE6FE Chinese Localization (GameCube)

**Simplified Chinese UI localization** for *World Soccer Winning Eleven 6 Final
Evolution* (GameCube, Konami, 2003) — work in progress.

[中文](README.md) | **English**

> Fan project. **No game image is included** — bring your own copy.

> **About the English version:** the English patch was completed by
> [migueljerico](https://github.com/migueljerico/we6fe-gcn-english) (v1.0).
> This project does not redo the English work; it focuses on the Chinese UI.
>
> This Chinese localization builds on the English work of **migueljerico** and
> **ADONF** — please see the Credits section at the end.

---

## Status

| Module | Status |
|---|---|
| Player ability panel (texture) | ✅ Chinese, verified in-game |
| Main menu (7 items + right panel) | ✅ Exhibition / League / Cup / Master League / Training / Edit / Settings |
| Mode entry page | ✅ New game / Load data / Info |
| Pre-match menu | ✅ Kick-off / Formation / Entry / Camera / Controller / Key config / Save formation |
| Match settings | ✅ Tournament type / duration / extra time / golden goal / PK / day-night / weather / difficulty / injury / substitution |
| Competition names | ✅ International / European / African / American / Asia-Oceania / Konami Cup |
| League fixtures & tables | ⬜ In progress |
| Master League screens | ⬜ Not started |
| Edit mode | ⬜ Not started |
| In-match pause menu | ⬜ Strings not located yet |
| Team names | ⬜ Out of scope for now |

---

## How the Chinese localization works

UI text lives in the ISO as **Shift-JIS strings**, but the **font is bitmap data**;
the two are handled separately.

### 1. Ability panel is a texture

A `256×512` `.tex` at **`0x3EF5460`** (4th zlib stream inside AFS entry #2077):

```
96-byte header + 16-colour RGB5A3 palette at 0x40 + 4bpp data at 0x60
GX 8×8 tiles, row-major inside the tile, high nibble first
the palette is a grey+alpha ramp: antialiasing comes from brightness, not alpha
```

### 2. Menu font is AFS entry #16233

```
table at 0xA0: 531 entries × 16 bytes (u16 SJIS code, metrics, u32 glyph offset)
glyphs: 20×20 px, each one its own zlib stream
decompressed size is fixed at 122,592 bytes
```

Two hard constraints:

- **The decompressed size cannot change.** Rebuilding the font (longer table, moved
  offsets) makes the game fail to load it and **all text disappears**. Only
  **in-place glyph replacement** works.
- **Greyscale must use the original value set** `{0, 61, 114, 173, 230, 255}`;
  uniform quantisation turns the text **yellow**.

### 3. Where Chinese glyphs come from

- **Reusing Japanese glyph slots**: `戦→战`, `対→对`, `編→编`, `練→练`, `設→设`,
  `習→习`, `開→开`, `時→时`, `環→环`, `際→际`, `場→场`, `効→效`, `節→节`, `間→间`
- **Cannibalising rare glyphs** for characters absent from the font
  (联/赛/师/辑/资/读/报/明/取/队/员/家/德/比 …), using rare kanji that never appear
  in the menus (霞/駒/臨/昇/削/穂/裂/況 …) and writing their codes in the text.

Addresses and offsets: [docs/zh-localization.md](docs/zh-localization.md).

---

## Installation

The Chinese build is a **work in progress** and not released as a patch yet.

### Ability panel texture (Dolphin, optional)

The panel can be written straight into the ISO; a standalone texture pack is also
provided: `textures/` (Chinese) or `textures_en/` (English), extracted to
`Dolphin Emulator\Load\Textures\GW6JEM\`.

---

## Repository layout

| Path | Contents |
|---|---|
| `tools/we6fe_zh.py` | **localization tool**: glyph injection / text writing / conflict audit |
| `tools/donor_map.json` | character → glyph slot mapping (93 entries) |
| `tools/zh_strings.json` | string table entries (175, with offsets and capacities) |
| `textures/`, `textures_en/` | ability panel textures (Chinese / English) |
| `save/` | companion save file (Chinese player names) |
| `docs/` | technical notes |
| `screenshots/` | result screenshots |
| `patches/` | early English patches, **no longer maintained** — use [migueljerico's version](https://github.com/migueljerico/we6fe-gcn-english) instead |

### Reproducing the Chinese build

```bash
pip install pillow

# 1. conflict audit (must report no conflicts)
python tools/we6fe_zh.py audit

# 2. inject glyphs (on top of the panel-only base)
python tools/we6fe_zh.py font base.iso out.iso

# 3. write the translations
python tools/we6fe_zh.py text out.iso out.iso
```

Both steps are driven by `donor_map.json` / `zh_strings.json`, so the current
progress is fully reproducible.

---

## Credits

### The English localization authors (where this project started)

None of this would exist without their work.

- **migueljerico** — author of [we6fe-gcn-english](https://github.com/migueljerico/we6fe-gcn-english),
  a **complete English v1.0** (all UI, team names, edit mode, save descriptions).
  More importantly, he patiently answered our questions and pointed us at the key
  clue about the font system (menu text is Shift-JIS; `0x8008BEC4` is a resource
  path resolver, not a glyph lookup). Finding the menu font came directly from his
  guidance.

- **ADONF** — author of English patch v0.3, the base miguel built on and the base
  we used for our early experiments (`we6fe_from_ADONF.ppf`).

- **Pino** — PS2 English translation, used as a terminology reference; several
  terms here follow his choices.

> If you just want to play in English, use migueljerico's patch — it is far more
> complete than the early English work in this repository.

### Tools and community

- **romhacking.net** community — PPF tooling and documentation
- **Dolphin** team — emulator and texture dumping, without which the UI textures
  would have been invisible

---

## Disclaimer

This repository contains only home-made tools and text, no game image.
Use it with a copy of the game you legally own. All original assets belong to KONAMI.
