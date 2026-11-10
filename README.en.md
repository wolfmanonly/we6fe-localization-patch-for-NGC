# WE6FE English Localization (GameCube)

English localization patch for **World Soccer Winning Eleven 6 Final Evolution**
(GameCube, Konami, 2003) — plus a **Simplified Chinese player-ability panel**.

[中文说明](README.md) | **English**

> Fan-made project. No game data is distributed here — you must own the original disc/ISO.

---

## What it does

The game shipped only in Japanese. This patch translates the UI to English:

| Area | Content |
|---|---|
| Main / Setup menu | KICK OFF, FORMATION, SOUND SET, CAMERA, MODE SELECT … |
| Pause menu | RESUME, TACTICS, FORMATION COPY … |
| Tactics | LINK OFF, LINK(%) … |
| Teams | every national and club team name |
| Edit mode | EDIT NAME, POSITION SET, ABILITY, DONE / DEFAULT … |
| Controller setup | MASH SHOOT BUTTON FOR LOOP SHOT 2, USE AS STICK INPUT |
| Formation screen | USER 1/2/3, DEFAULT, Position and defence type settings |
| Save notes | "This game saves 7 types of files…" (full page) |
| Memory card | Do not remove the memory card or turn off the power. |

The **player ability panel** is not text — it is a `256×512` texture baked into
`dt06`-style UI resources. It cannot be translated by ISO patching, so it ships as
a **Dolphin custom texture** in two versions:

- `textures/` — Simplified Chinese
- `textures_en/` — English

---

## Install

### 1. English patch

The patch is distributed as **two steps**, because the original clean ISO is not
included here and the base we could verify is the community English patch by ADONF.

```
Original Japanese ISO
  └─ ADONF v03 English patch     (third-party, NOT included — obtain it yourself)
       └─ patches/we6fe_from_ADONF.ppf            → this project's build
```

Apply with [ppf-o-matic](https://www.romhacking.net/utilities/336/) or Flips.

> **Why isn't ADONF's patch included?** It is someone else's work, so we don't
> redistribute it. Search for `WinningEleven6FE_GCN_english_ADONF_v03.ppf`
> (about 21 KB) — the base image after applying it has MD5 `68C8E010E09C4961C6C8122DC8132EDC`.
> `patches/we6fe_from_ADONF.ppf` was generated against exactly that image; if your
> MD5 differs, the patch will not apply correctly.

If you own a **clean Japanese ISO**
(MD5 `DB339F4D36B698E0C18DE99A91C0C165`), you can instead apply
`patches/we6fe_en_FINAL.ppf` directly — note this older patch does **not** include
the 20 text fixes added later (see `tools/apply_fixes.py`).

### 2. Ability panel texture (Dolphin)

1. Merge `textures/Load/` into your Dolphin user directory:
   ```
   %APPDATA%\Dolphin Emulator\
   ```
   Result: `...\Dolphin Emulator\Load\Textures\GW6JEM\tex1_256x512_....png`
2. Dolphin → **Graphics → Advanced → Load Custom Textures**
3. **Fully restart Dolphin** (textures are cached)

Swap `textures_en/...` in place of `textures/...` for the English panel.

### 3. Optional save with Chinese player names

`save/EM-GW6J-WE6F_GC_00000000OPT.gci` is an option file whose player names are
written in Chinese using Japanese kanji (e.g. 克洛斯 = Klose).

Dolphin → Tools → Memory Card Manager → Import. It does not conflict with the ISO
patch: the patch changes text, the save changes player data.

---

## Build from source

```bash
pip install pillow

# rebuild the final ISO from the ADONF-patched base
python tools/ppf_apply.py patches/we6fe_from_ADONF.ppf base.iso out.iso

# regenerate the ability panels (byte-identical to the shipped PNGs)
python tools/build_texture.py zh tools/panel_src.png tools
python tools/build_texture.py en tools/panel_src.png tools
```

`tools/apply_fixes.py` contains the 20 content-addressed text fixes; run it on any
build to (re)apply them:

```bash
python tools/apply_fixes.py out.iso
```

---

## Tools

| File | Purpose |
|---|---|
| `tools/gcm.py` | GCM/FST/AFS parser for GameCube images |
| `tools/ppf_apply.py` | PPF3 apply / diff / generate |
| `tools/apply_fixes.py` | content-addressed text replacements (20 slots) |
| `tools/build_texture.py` | generates the ability panel (zh / en) |
| `tools/panel_src.png` | base texture (256×512 RGBA) |

### Texture layout (calibrated)

- Left column: pitch `12.0`; `POSITION` at `y=0`, the rest from `y=35.4` (position row is 3 lines tall)
- Right column: pitch `11.8`, start `y=24`, **x must be 130** — anything left of 130 bleeds into page 1's sampling area and shows up as a vertical line of dots
- Bottom block: vertical labels, `x=1 + 13*i`, `y=421 + 13*k`
- Font: Microsoft YaHei Bold 12 px

---

## Known limitations

| Item | Reason |
|---|---|
| Player name plates | rendered as textures at runtime |
| Two column headers on the controller screen | not present in the ISO — likely textures |
| Long help texts | several hundred blocks, not translated |

---

## Credits

- **ADONF** — the original English PPF (v03) that this patch builds upon
  (not redistributed here)
- The PS2 localization community, for pointing out that the ability labels are images
- Dolphin Emulator, for texture dumping/replacement

See [NOTICE.md](NOTICE.md) for licensing details.
