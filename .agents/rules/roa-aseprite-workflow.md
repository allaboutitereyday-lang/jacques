# Rivals of Aether Workshop + Aseprite Pipeline Rules

These rules apply to all sprite work, palette updates, and GML scripting in `Tokita_Ohma`.

## 1. Scale & Coordinate Discipline (`small_sprites = 0`, `1:1` Native Arcade Density)
- Author pixel art in `aseprite/<name>.aseprite` at **1:1 game-pixel resolution** (`default_scale = 1`, character ~76–78px tall):
  - Movement & core states: `96×92` canvas, foot origin `(48, 86)`.
  - Attacks & taunt: `144×104` canvas, foot origin `(72, 94)`.
- Export both visual sprites and `hurtbox` sprites at `scale = 1` via `tools/build_sprites.py`.
- Never set `small_sprites = 1` in `init.gml`. Keeping `small_sprites = 0` with `1:1` strips guarantees exact alignment between visual sprites, `_hurt` strips, and `HG_HITBOX_X` / `HG_HITBOX_Y` coordinates.

## 2. Single Source of Truth (`sprites.json`)
- Every sprite strip (`sprites/<name>_strip<N>.png`), origin offset, and canvas size is registered in `sprites.json`.
- Never hand-edit `scripts/load.gml` offsets without updating `sprites.json`; run `python tools/build_sprites.py --sync-load` to regenerate `scripts/load.gml`.
- Never leave duplicate strip files. `tools/build_sprites.py` purges stale strips automatically.

## 3. Palette & Shader Discipline (`palettes/ohma.gpl`)
- Load `palettes/ohma.gpl` before drawing any sprite and keep `paletteLock: true` in Aseprite MCP `draw` calls.
- Keep HSV recolor slots strictly separated so `scripts/colors.gml` palette swaps never bleed into outlines, muscle lines, or white wraps:
  - **Protected Outlines & Wraps**: `#191418`, `#3a231c`, `#5c372a`, `#f2efe9`, `#c8c4be`, `#8a8684`
  - **Slot 0 (Skin)**: `#fde0bc`, `#f2be8e`, `#da9b6c` (base), `#b3714a`, `#824932`
  - **Slot 1 (Shorts)**: `#565b6e`, `#323644` (base), `#1d202a`
  - **Slot 2 (Crimson Trim)**: `#f27983`, `#c9384a` (base), `#7d1e2e`
  - **Slot 3 (Hair)**: `#5c4650`, `#36262e` (base), `#20161c`
- Only use `#00ff00` on the non-visual `hurtbox` layer.

## 4. Aseprite Layer Convention
Bottom-to-top layers in `aseprite/*.aseprite`:
1. `guides` *(non-exporting origin/floor crosshair at `y = origin_1x[1]`)*
2. `hurtbox` *(non-visual `#00ff00` capsule; exported separately when `has_hurtbox: true`)*
3. Visual character layer(s): either `body` (plus optional `vfx`) or clean separated rig layers (`leg-far`, `arm-far`, `torso`, `head`, `leg-near`, `arm-near`, `vfx`).

## 5. Mandatory Visual & Mechanical QA
- Always inspect with `look` (`compare` against reference, `preview`, `ascii`, and `filmstrip`) and `validate` in Aseprite MCP before saving.
- Remove any `reference` layer and hide `guides`/`hurtbox` before saving `.aseprite` files.
- After saving and exporting, run `python tools/build_sprites.py --check` to verify strip presence, UI asset dimensions, `load.gml` sync, and GML frame bounds.
