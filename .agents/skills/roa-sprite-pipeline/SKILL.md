---
name: roa-sprite-pipeline
description: Step-by-step workflow to author, rig, animate, visually verify, and export Tokita Ohma sprites from Aseprite MCP into Rivals of Aether Workshop strip PNGs and synced GML offsets.
---

# Rivals of Aether — Aseprite Sprite Pipeline

Use this runbook whenever creating or updating a sprite or attack animation for **Tokita Ohma**.

## 1. Pre-flight & Setup
1. Call `preflight` (Aseprite MCP) and verify `READY`.
2. Look up `<name>` in `sprites.json` to get `canvas_1x` (`[64, 48]` movement or `[112, 80]` attack), `origin_1x` (`[32, 42]` or `[56, 68]`), `expected_frames`, and `has_hurtbox`.
3. Check `scripts/attacks/<name>.gml` (if it's an attack) so key poses and window frame starts (`AG_WINDOW_ANIM_FRAME_START`, `AG_WINDOW_ANIM_FRAMES`) match the animation you are drawing.

## 2. Create or Open Document in Aseprite MCP
- **New sprite**:
  1. `sprite_manage` `op="new"` with `width`, `height` from `sprites.json`, `colorMode="rgb"`.
  2. Immediately load the master palette BEFORE drawing:
     `palette` `op="load"` `path="C:\\Users\\isawi\\AppData\\Local\\RivalsofAether\\workshop\\Tokita_Ohma\\palettes\\ohma.gpl"`.
  3. Call `sprite_info` to check the default layer name.
  4. Build the standard rig in one batched `layer` call (bottom-to-top):
     `guides`, `hurtbox`, `leg-far`, `arm-far`, `torso`, `head`, `leg-near`, `arm-near`, and `vfx` (for attacks).
- **Existing sprite**:
  1. `sprite_manage` `op="open"` `path="C:\\Users\\isawi\\AppData\\Local\\RivalsofAether\\workshop\\Tokita_Ohma\\aseprite\\<name>.aseprite"`.
  2. Call `sprite_info` and inspect with `look` `op="filmstrip"`.

## 3. Draw & Animate with Strict Rig & Palette Discipline
- Keep `paletteLock: true` on every `draw` call.
- Draw `guides` with a subtle floor line at `y = origin_1x[1]` and center tick at `x = origin_1x[0]`.
- Draw `hurtbox` as a clean `#00ff00` capsule covering Ohma's active body for each frame.
- Draw Frame 1 silhouette/parts per rig layer (`draw` `kind="grid"`), then hide `guides` and `hurtbox` and run `look` `op="preview"` + `look` `op="ascii"` before animating subsequent frames.
- Add animation frames with `frame` (`op="add"` / `op="duration"`), keeping feet grounded at `y = origin_1x[1]` on grounded moves.

## 4. Visual QA & Save
1. Ensure `guides` and `hurtbox` are hidden.
2. Call `look` `op="filmstrip"` to inspect spacing, silhouettes, and smears across all frames.
3. Call `validate` and fix any off-palette, stray, or broken-outline errors.
4. Save to `C:\Users\isawi\AppData\Local\RivalsofAether\workshop\Tokita_Ohma\aseprite\<name>.aseprite` via `sprite_manage` `op="save_as"` (or `op="save"`).

## 5. Export & Verify Integrity
Run from PowerShell in `C:\Users\isawi\AppData\Local\RivalsofAether\workshop\Tokita_Ohma`:
```powershell
python tools/build_sprites.py --only <name> --sync-load
python tools/build_sprites.py --check
```
If updating `idle`, also refresh derived UI portraits/icons:
```powershell
python tools/build_sprites.py --only idle hurtbox --generate-ui --sync-load
python tools/build_sprites.py --check
```
