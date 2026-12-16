#!/usr/bin/env python3
"""
Tokita Ohma — Aseprite to Rivals of Aether Workshop Build & Validation Pipeline.

Reads sprites.json as the single source of truth to:
  1. Export authored aseprite/<name>.aseprite files to 2x horizontal strip PNGs
     (excluding guides/hurtbox/reference layers for visuals, and exporting hurtbox
     layers separately when present).
  2. Optionally generate crisp 2x silhouette placeholder strips for un-drawn sprites.
  3. Generate/refresh all 8 required RoA Workshop UI PNGs using the exported idle sprite.
  4. Regenerate scripts/load.gml from sprites.json offsets.
  5. Validate strips, UI dimensions, load.gml sync, and GML attack frame counts.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "sprites.json"
SPRITES_DIR = ROOT / "sprites"
ASEPRITE_DIR = ROOT / "aseprite"
SCRIPTS_DIR = ROOT / "scripts"
ATTACKS_DIR = SCRIPTS_DIR / "attacks"
LOAD_GML_PATH = SCRIPTS_DIR / "load.gml"

# Ohma master palette hexes (matches 24-color palettes/ohma.gpl)
PAL = {
    "outline": (25, 20, 24, 255),
    "line_warm": (58, 35, 28, 255),
    "line_muscle": (92, 55, 42, 255),
    "white": (242, 239, 233, 255),
    "wrap_mid": (200, 196, 190, 255),
    "skin_spec": (253, 224, 188, 255),
    "skin_hi": (242, 190, 142, 255),
    "skin_base": (218, 155, 108, 255),
    "skin_sh": (179, 113, 74, 255),
    "skin_deep": (130, 73, 50, 255),
    "shorts_hi": (86, 91, 110, 255),
    "shorts_base": (50, 54, 68, 255),
    "shorts_sh": (29, 32, 42, 255),
    "trim_hi": (242, 121, 131, 255),
    "trim_base": (201, 56, 74, 255),
    "trim_sh": (125, 30, 46, 255),
    "hair_hi": (92, 70, 80, 255),
    "hair_base": (54, 38, 46, 255),
    "hair_sh": (32, 22, 28, 255),
    "vfx_crimson": (255, 42, 75, 255),
    "vfx_gold": (242, 190, 142, 255),
    "vfx_cyan": (77, 225, 255, 255),
    "hurtbox": (0, 255, 0, 255),
}

STRIP_RE_TEMPLATE = r"^{name}_strip(\d+)\.png$"


def load_manifest() -> dict:
    with MANIFEST_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def run_aseprite(aseprite_exe: str, args: List[str]) -> subprocess.CompletedProcess:
    if not Path(aseprite_exe).exists():
        raise FileNotFoundError(f"Aseprite executable not found: {aseprite_exe}")
    cmd = [aseprite_exe, "-b", *args]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(
            f"Aseprite CLI failed ({res.returncode}): {' '.join(cmd)}\n"
            f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}"
        )
    return res


def list_layers(aseprite_exe: str, ase_file: Path) -> List[str]:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_png = Path(tmpdir) / "layers.png"
        tmp_json = Path(tmpdir) / "layers.json"
        run_aseprite(
            aseprite_exe,
            ["--all-layers", str(ase_file), "--list-layers", "--sheet", str(tmp_png), "--data", str(tmp_json), "--format", "json-array"],
        )
        if not tmp_json.exists():
            return []
        with tmp_json.open("r", encoding="utf-8") as fh:
            meta = json.load(fh)
        return [layer["name"] for layer in meta.get("meta", {}).get("layers", []) if "name" in layer]


def remove_existing_strips(sprite_name: str) -> None:
    pattern = re.compile(STRIP_RE_TEMPLATE.format(name=re.escape(sprite_name)))
    for item in SPRITES_DIR.iterdir():
        if item.is_file() and pattern.match(item.name):
            item.unlink()


def find_strip_files(sprite_name: str) -> List[Tuple[Path, int]]:
    pattern = re.compile(STRIP_RE_TEMPLATE.format(name=re.escape(sprite_name)))
    matches: List[Tuple[Path, int]] = []
    if not SPRITES_DIR.exists():
        return matches
    for item in SPRITES_DIR.iterdir():
        if item.is_file():
            m = pattern.match(item.name)
            if m:
                matches.append((item, int(m.group(1))))
    return matches


def export_aseprite_strip(
    aseprite_exe: str,
    ase_file: Path,
    out_base_name: str,
    scale: int,
    ignore_layers: Optional[List[str]] = None,
    only_layer: Optional[str] = None,
    frame_index: Optional[int] = None,
) -> int:
    """Export an .aseprite file to sprites/<out_base_name>_strip<N>.png and return N."""
    layers = list_layers(aseprite_exe, ase_file)
    if only_layer is not None and only_layer not in layers:
        raise ValueError(f"Layer '{only_layer}' not found in {ase_file.name}: {layers}")

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_png = Path(tmpdir) / f"{out_base_name}.png"
        tmp_json = Path(tmpdir) / f"{out_base_name}.json"
        tmp_lua = Path(tmpdir) / "export_strip.lua"

        ignore_set = set(ignore_layers or [])
        lua_lines = [
            f'local spr = app.open({json.dumps(str(ase_file))})',
            'for _, layer in ipairs(spr.layers) do',
        ]
        if only_layer is not None:
            lua_lines.append(f'  layer.isVisible = (layer.name == {json.dumps(only_layer)})')
        else:
            # Hide excluded layers and force all visual layers visible
            cond = " and ".join(f'layer.name ~= {json.dumps(n)}' for n in sorted(ignore_set)) or "true"
            lua_lines.append(f'  layer.isVisible = ({cond})')
        lua_lines.extend([
            'end',
            f'spr:resize(spr.width * {scale}, spr.height * {scale})' if False else '',
            'app.command.ExportSpriteSheet {',
            '  ui = false,',
            '  askOverwrite = false,',
            '  type = SpriteSheetType.HORIZONTAL,',
            '  columns = 0,',
            '  rows = 0,',
            '  width = 0,',
            '  height = 0,',
            '  bestFit = false,',
            '  padding = 0,',
            '  innerPadding = 0,',
            '  extrude = false,',
            '  trim = false,',
            '  splitLayers = false,',
            '  splitTags = false,',
            '  listLayers = true,',
            '  listTags = false,',
            '  listSlices = false,',
            f'  textureFilename = {json.dumps(str(tmp_png))},',
            f'  dataFilename = {json.dumps(str(tmp_json))},',
            '  dataFormat = SpriteSheetDataFormat.JSON_ARRAY,',
            '  openGenerated = false,',
            '}',
            'spr:close()',
        ])
        tmp_lua.write_text("\n".join(line for line in lua_lines if line), encoding="utf-8")

        run_aseprite(aseprite_exe, ["--script", str(tmp_lua)])

        with tmp_json.open("r", encoding="utf-8") as fh:
            meta = json.load(fh)
        frames = meta.get("frames", [])
        frame_count = len(frames)
        if frame_count < 1:
            raise RuntimeError(f"Exported 0 frames from {ase_file.name}")

        img = Image.open(tmp_png).convert("RGBA")
        if scale != 1:
            img = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)

        if frame_index is not None:
            if frame_index < 0 or frame_index >= frame_count:
                raise IndexError(f"frame_index {frame_index} out of range for {ase_file.name} ({frame_count} frames)")
            fw = img.width // frame_count
            img = img.crop((frame_index * fw, 0, (frame_index + 1) * fw, img.height))
            frame_count = 1

        SPRITES_DIR.mkdir(parents=True, exist_ok=True)
        remove_existing_strips(out_base_name)
        dest = SPRITES_DIR / f"{out_base_name}_strip{frame_count}.png"
        img.save(dest)
        return frame_count


def draw_placeholder_fighter(
    draw: ImageDraw.ImageDraw,
    ox: int,
    oy: int,
    name: str,
    frame_idx: int,
    total_frames: int,
    is_hurtbox: bool,
) -> None:
    """Draw a clean 1:1 (~74px tall) martial-artist placeholder aligned to foot origin (ox, oy)."""
    if is_hurtbox:
        if name in ("crouch", "crouchbox"):
            draw.rectangle([ox - 16, oy - 46, ox + 16, oy - 1], fill=PAL["hurtbox"])
        else:
            draw.rectangle([ox - 16, oy - 74, ox + 16, oy - 1], fill=PAL["hurtbox"])
        return

    bob = -1 if (frame_idx % 2 == 1 and total_frames > 1) else 0
    lean = 0
    crouch = name in ("crouch", "dtilt", "dstrong", "land", "landinglag")
    air = name in ("jump", "doublejump", "nair", "fair", "bair", "uair", "dair", "airdodge", "pratfall", "walljump")
    dash = name in ("dash", "dashstart", "dattack", "fspecial", "roll_forward", "roll_backward")

    if dash:
        lean = 6
    if name == "hurt":
        lean = -5

    torso_h = 18 if crouch else 24
    hip_y = oy - (20 if crouch else 34) + bob
    chest_y = hip_y - torso_h
    head_y = chest_y - 16

    # Far leg & foot
    draw.polygon([(ox - 14, hip_y), (ox - 5, hip_y), (ox - 12, oy - 1), (ox - 20, oy - 1)], fill=PAL["skin_sh"], outline=PAL["line_warm"])
    draw.polygon([(ox - 15, hip_y - 2), (ox - 3, hip_y - 2), (ox - 5, hip_y + 13), (ox - 17, hip_y + 13)], fill=PAL["shorts_sh"], outline=PAL["outline"])
    # Near leg & foot
    draw.polygon([(ox + 3, hip_y), (ox + 13, hip_y), (ox + 15, oy - 1), (ox + 6, oy - 1)], fill=PAL["skin_base"], outline=PAL["line_warm"])
    draw.polygon([(ox + 1, hip_y - 2), (ox + 14, hip_y - 2), (ox + 15, hip_y + 13), (ox + 2, hip_y + 13)], fill=PAL["shorts_base"], outline=PAL["outline"])

    # Torso & shorts waistband
    draw.rectangle(
        [ox - 12 + lean, chest_y, ox + 12 + lean, hip_y],
        fill=PAL["skin_base"],
        outline=PAL["line_warm"],
    )
    draw.line([ox + lean, chest_y + 3, ox + lean, hip_y - 4], fill=PAL["line_muscle"])
    draw.rectangle([ox - 12 + lean, hip_y - 3, ox + 12 + lean, hip_y + 4], fill=PAL["shorts_base"], outline=PAL["outline"])
    draw.line([ox - 11 + lean, hip_y - 1, ox + 11 + lean, hip_y - 1], fill=PAL["trim_base"])

    # Lead & rear guard fists with white wraps
    draw.rectangle([ox + 12 + lean, chest_y + 3, ox + 22 + lean, chest_y + 14], fill=PAL["white"], outline=PAL["outline"])
    draw.rectangle([ox - 6 + lean, chest_y + 6, ox + 4 + lean, chest_y + 17], fill=PAL["white"], outline=PAL["outline"])

    # Head + spiky hair
    draw.rectangle([ox - 7 + lean, head_y, ox + 8 + lean, chest_y], fill=PAL["skin_base"], outline=PAL["line_warm"])
    draw.rectangle([ox - 10 + lean, head_y - 4, ox + 9 + lean, head_y + 4], fill=PAL["hair_base"], outline=PAL["outline"])
    draw.rectangle([ox + 2 + lean, head_y + 6, ox + 5 + lean, head_y + 7], fill=PAL["outline"])
    draw.point((ox + 4 + lean, head_y + 7), fill=PAL["white"])

    # Attack / state active accent
    is_active = (
        name not in ("idle", "walk", "walkturn", "dash", "dashstart", "dashstop", "dashturn",
                     "jumpstart", "jump", "doublejump", "walljump", "pratfall", "land",
                     "landinglag", "crouch", "hurt", "plat", "tech", "waveland")
        and frame_idx == max(1, total_frames // 2)
    )
    if is_active:
        vfx_color = PAL["vfx_crimson"] if "special" in name or "strong" in name else PAL["vfx_gold"]
        if "dspecial" in name or "dstrong" in name:
            vfx_color = PAL["vfx_cyan"]
        if name in ("uair", "ustrong", "utilt", "uspecial"):
            draw.rectangle([ox - 4, head_y - 22, ox + 10, head_y], fill=vfx_color, outline=PAL["outline"])
        elif name in ("dair", "dtilt", "dstrong"):
            draw.rectangle([ox + 8, hip_y, ox + 36, oy - 2], fill=vfx_color, outline=PAL["outline"])
        elif name == "bair":
            draw.rectangle([ox - 40, chest_y + 2, ox - 10, chest_y + 15], fill=vfx_color, outline=PAL["outline"])
        elif name in ("nair", "parry", "dspecial"):
            draw.ellipse([ox - 26, chest_y - 6, ox + 26, oy - 4], outline=vfx_color, width=2)
        else:
            draw.rectangle([ox + 12, chest_y + 1, ox + 42, chest_y + 14], fill=vfx_color, outline=PAL["outline"])
    elif air:
        draw.line([ox - 14, oy + 1, ox + 14, oy + 1], fill=PAL["vfx_cyan"])


def generate_placeholder_strip(entry: dict, scale: int, hurtbox_only: bool = False) -> int:
    w1, h1 = entry["canvas_1x"]
    ox1, oy1 = entry["origin_1x"]
    frames = entry["expected_frames"]
    name = entry["name"]

    out_name = f"{name}_hurt" if hurtbox_only else name
    if entry.get("is_hurtbox_only"):
        out_name = name

    strip_1x = Image.new("RGBA", (w1 * frames, h1), (0, 0, 0, 0))
    for i in range(frames):
        frame_img = Image.new("RGBA", (w1, h1), (0, 0, 0, 0))
        d = ImageDraw.Draw(frame_img)
        draw_placeholder_fighter(
            d, ox1, oy1, name, i, frames,
            is_hurtbox=(hurtbox_only or bool(entry.get("is_hurtbox_only"))),
        )
        strip_1x.paste(frame_img, (i * w1, 0))

    scaled = strip_1x.resize((w1 * frames * scale, h1 * scale), Image.Resampling.NEAREST)
    SPRITES_DIR.mkdir(parents=True, exist_ok=True)
    remove_existing_strips(out_name)
    dest = SPRITES_DIR / f"{out_name}_strip{frames}.png"
    scaled.save(dest)
    return frames


def extract_first_frame_idle() -> Optional[Image.Image]:
    strips = find_strip_files("idle")
    if not strips:
        return None
    path, count = strips[0]
    img = Image.open(path).convert("RGBA")
    fw = img.width // max(1, count)
    return img.crop((0, 0, fw, img.height))


def crop_subject_bbox(frame: Image.Image) -> Image.Image:
    bbox = frame.getbbox()
    if not bbox:
        return frame
    return frame.crop(bbox)


def fit_nearest(img: Image.Image, target_w: int, target_h: int, pad: int = 2) -> Image.Image:
    subj = crop_subject_bbox(img)
    avail_w = max(1, target_w - pad * 2)
    avail_h = max(1, target_h - pad * 2)
    scale = max(1, min(avail_w // max(1, subj.width), avail_h // max(1, subj.height)))
    if subj.width > avail_w or subj.height > avail_h:
        ratio = min(avail_w / subj.width, avail_h / subj.height)
        nw = max(1, int(subj.width * ratio))
        nh = max(1, int(subj.height * ratio))
    else:
        nw = subj.width * scale
        nh = subj.height * scale
    return subj.resize((nw, nh), Image.Resampling.NEAREST)


def generate_ui_assets(manifest: dict) -> None:
    idle_frame = extract_first_frame_idle()
    if idle_frame is None:
        raise RuntimeError("Cannot generate UI assets without sprites/idle_strip*.png")

    subj = crop_subject_bbox(idle_frame)
    # Upper-body portrait crops for HUD / charselect / portrait
    upper = subj.crop((0, 0, subj.width, max(8, int(subj.height * 0.42))))

    # 1. portrait.png (350x350)
    portrait = Image.new("RGBA", (350, 350), (0, 0, 0, 0))
    p_draw = ImageDraw.Draw(portrait)
    p_draw.ellipse([24, 24, 326, 326], fill=(33, 23, 32, 220), outline=PAL["trim_base"], width=6)
    fitted_p = fit_nearest(subj, 300, 300, pad=10)
    portrait.paste(fitted_p, ((350 - fitted_p.width) // 2, (350 - fitted_p.height) // 2), fitted_p)
    portrait.save(ROOT / "portrait.png")

    # 2. charselect.png (102x72)
    cs = Image.new("RGBA", (102, 72), (24, 18, 28, 255))
    cs_draw = ImageDraw.Draw(cs)
    cs_draw.rectangle([0, 0, 101, 71], outline=PAL["trim_base"], width=2)
    cs_upper = subj.crop((0, 0, subj.width, max(8, int(subj.height * 0.43))))
    fitted_cs = fit_nearest(cs_upper, 98, 68, pad=1)
    cs.paste(fitted_cs, ((102 - fitted_cs.width) // 2, 72 - fitted_cs.height - 2), fitted_cs)
    cs.save(ROOT / "charselect.png")

    # 3. hud.png (48x32) & 4. hurt.png (48x32)
    hud = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    hud_upper = subj.crop((0, 0, subj.width, max(8, int(subj.height * 0.39))))
    fitted_hud = fit_nearest(hud_upper, 46, 30, pad=1)
    hud.paste(fitted_hud, ((48 - fitted_hud.width) // 2, 32 - fitted_hud.height), fitted_hud)
    hud.save(ROOT / "hud.png")

    hurt_img = hud.copy()
    r, g, b, a = hurt_img.split()
    red_tint = Image.merge("RGBA", (
        r.point(lambda v: min(255, int(v * 1.3 + 45))),
        g.point(lambda v: int(v * 0.55)),
        b.point(lambda v: int(v * 0.55)),
        a,
    ))
    red_tint.save(ROOT / "hurt.png")

    # 5. icon.png (15x15)
    icon = Image.new("RGBA", (15, 15), (33, 23, 32, 255))
    icon_draw = ImageDraw.Draw(icon)
    icon_draw.rectangle([0, 0, 14, 14], outline=PAL["trim_base"])
    head_crop = subj.crop((0, 0, subj.width, max(6, int(subj.height * 0.28))))
    fitted_icon = fit_nearest(head_crop, 13, 13, pad=1)
    icon.paste(fitted_icon, ((15 - fitted_icon.width) // 2, (15 - fitted_icon.height) // 2), fitted_icon)
    icon.save(ROOT / "icon.png")

    # 6. offscreen.png (34x34)
    off = Image.new("RGBA", (34, 34), (0, 0, 0, 0))
    off_draw = ImageDraw.Draw(off)
    off_draw.ellipse([1, 1, 32, 32], fill=(26, 20, 32, 235), outline=PAL["trim_base"], width=2)
    fitted_off = fit_nearest(upper, 26, 26, pad=1)
    off.paste(fitted_off, ((34 - fitted_off.width) // 2, (34 - fitted_off.height) // 2), fitted_off)
    off.save(ROOT / "offscreen.png")

    # 7. result_small.png (79x31)
    res_sm = Image.new("RGBA", (79, 31), (22, 18, 26, 255))
    res_draw = ImageDraw.Draw(res_sm)
    res_draw.rectangle([0, 0, 78, 30], outline=PAL["trim_base"])
    res_upper = subj.crop((0, 0, subj.width, max(8, int(subj.height * 0.37))))
    fitted_res = fit_nearest(res_upper, 40, 29, pad=1)
    res_sm.paste(fitted_res, (6, 31 - fitted_res.height), fitted_res)
    res_draw.rectangle([48, 8, 72, 11], fill=PAL["trim_base"])
    res_draw.rectangle([48, 15, 68, 17], fill=PAL["white"])
    res_draw.rectangle([48, 20, 62, 22], fill=PAL["shorts_hi"])
    res_sm.save(ROOT / "result_small.png")

    # 8. preview.png (960x540)
    prev = Image.new("RGBA", (960, 540), (20, 15, 24, 255))
    pr_draw = ImageDraw.Draw(prev)
    pr_draw.rectangle([20, 20, 939, 519], outline=PAL["trim_base"], width=6)
    pr_draw.ellipse([260, 50, 700, 490], fill=(42, 24, 38, 255), outline=PAL["vfx_crimson"], width=4)
    fitted_prev = fit_nearest(subj, 420, 420, pad=10)
    prev.paste(fitted_prev, ((960 - fitted_prev.width) // 2, (540 - fitted_prev.height) // 2), fitted_prev)
    prev.save(ROOT / "preview.png")


def build_load_gml_text(manifest: dict) -> str:
    scale = int(manifest["default_scale"])
    lines = [
        "// Tokita Ohma - Sprite Offsets (Auto-generated by tools/build_sprites.py from sprites.json)",
        "// Movement, Hurtbox & State Sprites",
    ]
    for entry in manifest["sprites"]:
        if entry["category"] in ("movement", "hurtbox"):
            ox, oy = entry["origin_1x"]
            lines.append(f'sprite_change_offset("{entry["name"]}", {ox * scale}, {oy * scale});')

    lines.append("")
    lines.append("// Attack & Taunt Sprites (1:1 aligned with HG_HITBOX_X / HG_HITBOX_Y)")
    for entry in manifest["sprites"]:
        if entry["category"] == "attack":
            ox, oy = entry["origin_1x"]
            lines.append(f'sprite_change_offset("{entry["name"]}", {ox * scale}, {oy * scale});')
            if entry.get("has_hurtbox"):
                lines.append(f'sprite_change_offset("{entry["name"]}_hurt", {ox * scale}, {oy * scale});')

    return "\n".join(lines) + "\n"


def sync_load_gml(manifest: dict) -> None:
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    LOAD_GML_PATH.write_text(build_load_gml_text(manifest), encoding="utf-8")


def validate_project(manifest: dict) -> List[str]:
    errors: List[str] = []
    strip_counts: Dict[str, int] = {}

    for entry in manifest["sprites"]:
        name = entry["name"]
        matches = find_strip_files(name)
        if len(matches) == 0:
            errors.append(f"Missing sprite strip for '{name}' (expected sprites/{name}_strip*.png)")
        elif len(matches) > 1:
            errors.append(f"Duplicate strip files for '{name}': {[p.name for p, _ in matches]}")
        else:
            strip_path, count = matches[0]
            strip_counts[name] = count
            w1, h1 = entry["canvas_1x"]
            scale = int(manifest["default_scale"])
            with Image.open(strip_path) as img:
                exp_w, exp_h = w1 * count * scale, h1 * scale
                if img.size != (exp_w, exp_h):
                    errors.append(
                        f"{strip_path.name} size {img.size} != expected {(exp_w, exp_h)} "
                        f"for {count} frames at {scale}x"
                    )

        if entry.get("has_hurtbox"):
            hname = f"{name}_hurt"
            hmatches = find_strip_files(hname)
            if len(hmatches) != 1:
                errors.append(f"Expected exactly 1 hurtbox strip for '{hname}', found {len(hmatches)}")
            elif name in strip_counts and hmatches[0][1] != strip_counts[name]:
                errors.append(
                    f"Hurtbox strip {hmatches[0][0].name} frame count {hmatches[0][1]} != "
                    f"visual frame count {strip_counts[name]}"
                )

    for ui_name, dims in manifest["ui_assets"].items():
        ui_path = ROOT / ui_name
        if not ui_path.exists():
            errors.append(f"Missing UI asset: {ui_name}")
        else:
            with Image.open(ui_path) as img:
                if list(img.size) != dims:
                    errors.append(f"UI asset {ui_name} size {list(img.size)} != expected {dims}")

    expected_load = build_load_gml_text(manifest)
    if not LOAD_GML_PATH.exists():
        errors.append("Missing scripts/load.gml")
    else:
        actual_load = LOAD_GML_PATH.read_text(encoding="utf-8")
        if actual_load.replace("\r\n", "\n") != expected_load.replace("\r\n", "\n"):
            errors.append("scripts/load.gml is out of sync with sprites.json (run --sync-load)")

    # Validate attack GML window frame ranges against exported strip counts
    start_re = re.compile(
        r"set_window_value\s*\(\s*\w+\s*,\s*(\d+)\s*,\s*AG_WINDOW_ANIM_FRAME_START\s*,\s*(\d+)\s*\)"
    )
    len_re = re.compile(
        r"set_window_value\s*\(\s*\w+\s*,\s*(\d+)\s*,\s*AG_WINDOW_ANIM_FRAMES\s*,\s*(\d+)\s*\)"
    )
    for entry in manifest["sprites"]:
        if entry["category"] != "attack":
            continue
        name = entry["name"]
        gml_path = ATTACKS_DIR / f"{name}.gml"
        if not gml_path.exists():
            errors.append(f"Missing attack script: scripts/attacks/{name}.gml")
            continue
        if name not in strip_counts:
            continue
        text = gml_path.read_text(encoding="utf-8")
        starts = {int(w): int(v) for w, v in start_re.findall(text)}
        lengths = {int(w): int(v) for w, v in len_re.findall(text)}
        max_frames = strip_counts[name]
        for win_id in sorted(set(starts.keys()) | set(lengths.keys())):
            s = starts.get(win_id, 0)
            l = lengths.get(win_id, 1)
            if s + l > max_frames:
                errors.append(
                    f"scripts/attacks/{name}.gml window {win_id} accesses frames [{s}..{s + l - 1}], "
                    f"but sprites/{name}_strip{max_frames}.png only has {max_frames} frames"
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Build & validate Tokita Ohma RoA Workshop sprites.")
    parser.add_argument("--only", nargs="+", help="Only process specific sprite names from sprites.json.")
    parser.add_argument("--generate-placeholders", action="store_true", help="Create 2x placeholder strips for missing .aseprite sources.")
    parser.add_argument("--sync-load", action="store_true", help="Regenerate scripts/load.gml from sprites.json.")
    parser.add_argument("--generate-ui", action="store_true", help="Generate root RoA UI PNGs using exported idle sprite.")
    parser.add_argument("--check", action="store_true", help="Validate sprites, UI PNGs, load.gml, and GML frame bounds.")
    args = parser.parse_args()

    manifest = load_manifest()
    ase_exe = manifest["aseprite_exe"]
    scale = int(manifest["default_scale"])
    ignore_layers = manifest.get("exclude_visual_layers", ["guides", "hurtbox", "reference"])
    hurtbox_layer = manifest.get("hurtbox_layer", "hurtbox")

    only_set = set(args.only) if args.only else None

    if not args.check or args.only or args.generate_placeholders:
        for entry in manifest["sprites"]:
            name = entry["name"]
            if only_set and name not in only_set:
                continue

            if entry.get("is_hurtbox_only"):
                src_rel = entry.get("hurtbox_source")
                src_path = (ROOT / src_rel) if src_rel else (ASEPRITE_DIR / f"{name}.aseprite")
                if src_path.exists():
                    layers = list_layers(ase_exe, src_path)
                    if hurtbox_layer in layers:
                        n = export_aseprite_strip(
                            ase_exe,
                            src_path,
                            name,
                            scale,
                            only_layer=hurtbox_layer,
                            frame_index=entry.get("hurtbox_frame"),
                        )
                        print(f"[EXPORT HURTBOX] {name}_strip{n}.png <- {src_path.name}")
                        continue
                if args.generate_placeholders:
                    n = generate_placeholder_strip(entry, scale, hurtbox_only=True)
                    print(f"[PLACEHOLDER]    {name}_strip{n}.png")
                continue

            ase_file = ASEPRITE_DIR / f"{name}.aseprite"
            if ase_file.exists():
                n = export_aseprite_strip(
                    ase_exe, ase_file, name, scale, ignore_layers=ignore_layers
                )
                print(f"[EXPORT]         {name}_strip{n}.png <- {ase_file.name}")
                if entry.get("has_hurtbox"):
                    layers = list_layers(ase_exe, ase_file)
                    if hurtbox_layer in layers:
                        hn = export_aseprite_strip(
                            ase_exe, ase_file, f"{name}_hurt", scale, only_layer=hurtbox_layer
                        )
                        print(f"[EXPORT HURTBOX] {name}_hurt_strip{hn}.png <- {ase_file.name}")
                    elif args.generate_placeholders:
                        temp_entry = dict(entry, expected_frames=n)
                        hn = generate_placeholder_strip(temp_entry, scale, hurtbox_only=True)
                        print(f"[PLACEHOLDER]    {name}_hurt_strip{hn}.png")
            elif args.generate_placeholders:
                n = generate_placeholder_strip(entry, scale, hurtbox_only=False)
                print(f"[PLACEHOLDER]    {name}_strip{n}.png")
                if entry.get("has_hurtbox"):
                    hn = generate_placeholder_strip(entry, scale, hurtbox_only=True)
                    print(f"[PLACEHOLDER]    {name}_hurt_strip{hn}.png")

    if args.sync_load:
        sync_load_gml(manifest)
        print("[SYNC]           scripts/load.gml updated from sprites.json")

    if args.generate_ui:
        generate_ui_assets(manifest)
        print("[UI]             Generated 8 root UI PNGs from idle sprite")

    if args.check:
        errors = validate_project(manifest)
        if errors:
            print(f"\n[CHECK FAILED] {len(errors)} issue(s) found:")
            for err in errors:
                print(f"  - {err}")
            return 1
        print("[CHECK PASSED]   All sprites, UI assets, load.gml offsets, and GML frame bounds are valid.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
