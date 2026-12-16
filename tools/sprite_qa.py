"""Pre-preview QA for Shinji sprites. Run before posting any preview.

    python tools/shinji_qa.py sprites/walk_strip8.png [--frame-w 96] [--wrap F:KX,KY,AX,AY ...]
        [--airborne all|2,3] [--bob N] [--lean N]   (overrides the per-animation PRESETS)

Checks every frame of a strip against idle frame 1 (the master template):
  palette   every opaque pixel is in palettes/ohma.gpl
  ground    lowest opaque row == template ground row (feet planted, no float)
  hip       top row of the shorts == template row +/- allowed bob, and the
            shorts' centre stays under the torso (no sliding waist)
  outline   every silhouette-edge pixel is near-black #191418, and no warm-brown
            line colours (#3a231c, #5c372a) remain inside; --legacy-outline
            accepts the old warm style
  anatomy   body (minus VFX colours) is ONE connected blob, and no part of
            >=15 px hangs on by a 1px neck (smear frames drawn in
            body colours may trip this: check by eye)
  specks    no 1px near-black dots in skin/wraps; on the hands (within 6px
            of a wrap band) no 2-12px floating black blobs and no 2x2 filled black
  wrist     each wrap band is joined by >=2px of skin on both the fist and
            forearm side; the fist's centre sits within 70% of its half-width
            of the wrap's centre (not slid off sideways); and the fist doesn't
            shift >2.5px relative to its wrap between consecutive frames.
            White blocks of 46-90px are reported as warnings
  limbs     with keypoints in tools/rigs/<anim>.json: upper arm/forearm,
            thigh/shin and shoulder-wrist / hip-ankle reach are each no more
            than 10% (+1px) longer than idle F1's (tools/rigs/idle.json).
            Bent or foreshortened limbs may be shorter, never longer
  holes     fail on enclosed transparent pinholes <=8px; larger enclosed
            gaps (e.g. between a bent arm and the torso) only warn
  wrap fit  each wrap band (+outline) is no wider than the forearm +1px
  strays    no orphan pixels (opaque with 0 opaque 8-neighbours)
  wraps     optional: white band starts 4.5-8px from the knuckle along the
            forearm axis (pass knuckle x,y and axis toward the elbow per fist)
Exit code 1 if anything fails.
"""
import argparse, math, re, sys
from PIL import Image

ROOT = __file__.rsplit("tools", 1)[0]
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
PAL = {tuple(map(int, l.split()[:3])) for l in open(ROOT + "palettes/ohma.gpl")
       if re.match(r"\s*\d+\s+\d+\s+\d+", l)}
SHORTS = {hx(c) for c in ("#565b6e", "#323644", "#1d202a")}
OUTLINE = hx("#191418")  # silhouette outline is near-black all round (decided 2026-12-15)
LEGACY_EDGE = {hx(c) for c in ("#191418", "#3a231c", "#5c372a", "#1d202a", "#20161c",
                               "#7d1e2e", "#824932", "#8a8684", "#323644", "#36262e")}
EDGE_OK = {OUTLINE}
WARM_LINES = {hx("#3a231c"), hx("#5c372a")}  # retired 2026-12-15: interior lines are near-black too
WRAP = hx("#f2efe9")
BOB = 2  # px the waist may rise/fall in idle/walk
# Per-animation allowances, keyed by the strip name before "_strip".
#   bob: hip row may move this far from idle F1 (grounded frames only)
#   lean: shorts centre may sit this far from the ribcage centre (forward lean)
#   airborne: frames with no ground/hip-row check ("all" or a set of indexes)
GROUNDED = dict(bob=2, lean=4, airborne=set())
RUN = dict(bob=6, lean=14, airborne=set())  # forward lean puts the ribcage ahead of the hips
SKID = dict(bob=6, lean=22, airborne=set())  # dashstop lean-back
CROUCH = dict(bob=16, lean=14, airborne=set())  # anticipation/landing squats drop the hips
AIR = dict(bob=0, lean=8, airborne="all")
ATTACK = dict(bob=10, lean=12, airborne=set())  # torso twist on crosses
PRESETS = {
    **{k: GROUNDED for k in ("idle", "walk", "walkturn", "hurt")},
    **{k: RUN for k in ("dash", "dashturn", "run", "waveland", "parry", "roll_forward", "roll_backward", "tech")},
    "dashstop": SKID,
    **{k: CROUCH for k in ("dashstart", "crouch", "land", "landinglag", "jumpstart")},
    **{k: AIR for k in ("jump", "doublejump", "walljump", "airdodge", "pratfall", "pratland", "nair", "fair", "bair", "uair", "dair", "bighurt", "uphurt", "downhurt", "hurtground")},
    **{k: ATTACK for k in ("jab", "ftilt", "utilt", "dtilt", "dattack", "fstrong", "ustrong", "dstrong", "nspecial", "fspecial", "uspecial", "dspecial", "taunt")},
}


def frames(path, fw):
    im = Image.open(path).convert("RGBA")
    return [im.crop((i * fw, 0, i * fw + fw, im.height)) for i in range(im.width // fw)]


def stats(f):
    p, (w, h) = f.load(), f.size
    op = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3] > 0
    pts = [(x, y) for y in range(h) for x in range(w) if op(x, y)]
    sh = [(x, y) for x, y in pts if p[x, y][:3] in SHORTS]
    top = min(y for _, y in sh) if sh else None
    cx = sum(x for x, y in sh if y <= top + 2) / max(1, sum(1 for _, y in sh if y <= top + 2)) if sh else None
    torso = [x for x, y in pts if top and top - 8 <= y < top]
    return dict(
        ground=max(y for _, y in pts),
        hip=top, hip_cx=cx, torso_cx=sum(torso) / len(torso) if torso else None,
        warm=sum(1 for x, y in pts if p[x, y][:3] in WARM_LINES),
        off=sorted({p[x, y][:3] for x, y in pts if p[x, y][:3] not in PAL}),
        gaps=[(x, y) for x, y in pts if p[x, y][:3] not in EDGE_OK and
              any(not op(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))],
        strays=[(x, y) for x, y in pts if not any(op(x + dx, y + dy) for dx in (-1, 0, 1)
                                                  for dy in (-1, 0, 1) if dx or dy)],
        p=p)


VFX = {hx(c) for c in ("#ff2a4b", "#ff9eb5", "#4de1ff", "#00ff00")}  # effect/hurtbox colours: not body


def blobs(mask, eight=True):
    """Connected components of a set of (x, y) points, largest first."""
    left, out = set(mask), []
    nb = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx or dy) and (eight or not (dx and dy))]
    while left:
        st = [left.pop()]; comp = [st[0]]
        while st:
            x, y = st.pop()
            for dx, dy in nb:
                n = (x + dx, y + dy)
                if n in left:
                    left.remove(n); st.append(n); comp.append(n)
        out.append(comp)
    return sorted(out, key=len, reverse=True)


def anatomy(f, neck_min=15):
    """Detached parts, and parts hanging on by a neck 1px wide.
    A "thin" pixel has empty space on both opposite sides along some axis
    (left+right, up+down, or either diagonal pair). Removing thin pixels
    cuts 1px bridges; if the body then splits into two pieces of >=neck_min
    px each, the smaller piece was attached by a 1px neck."""
    p, (w, h) = f.load(), f.size
    body = {(x, y) for y in range(h) for x in range(w) if p[x, y][3] and p[x, y][:3] not in VFX}
    parts = [b for b in blobs(body) if len(b) > 1]  # single px are reported as strays
    axes = (((1, 0), (-1, 0)), ((0, 1), (0, -1)), ((1, 1), (-1, -1)), ((1, -1), (-1, 1)))
    core = {(x, y) for x, y in body if not any((x + a[0], y + a[1]) not in body and (x + b[0], y + b[1]) not in body
                                                 for a, b in axes)}
    necks = [b for b in blobs(core)[1:] if len(b) >= neck_min]
    return parts, necks


WRAPS = {hx(c) for c in ("#f2efe9", "#c8c4be", "#8a8684")}
SKIN = {hx(c) for c in ("#fde0bc", "#f2be8e", "#da9b6c", "#b3714a", "#824932")}


def specks(f):
    """Near-black dots of 1-2px floating inside skin or wraps. Face details in
    the top 19px of the body are allowed unless a wrapped fist is beside them (not touching
    the outline or any line). 2px dots only count within 6px of a wrap, i.e.
    on the hands, where broken muscle dashes don't belong."""
    p, (w, h) = f.load(), f.size
    col = lambda x, y: p[x, y][:3] if 0 <= x < w and 0 <= y < h and p[x, y][3] else None
    blk = {(x, y) for y in range(h) for x in range(w) if col(x, y) == OUTLINE}
    wr = [pt for b in blobs({(x, y) for y in range(h) for x in range(w) if col(x, y) in WRAPS})
          if len(b) >= 4 for pt in b]  # real wrap bands only, not eye whites
    top = min((y for y in range(h) for x in range(w) if p[x, y][3]), default=0)
    near = lambda pts: any(abs(x - a) <= 6 and abs(y - c) <= 6 for x, y in pts for a, c in wr)
    out = []
    for b in blobs(blk):
        # 3-12px black blob floating on a hand (not touching the outline)
        if 3 <= len(b) <= 12 and near(b) and not any(
                col(x + dx, y + dy) is None for x, y in b for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
            out.append(min(b)); continue
        if len(b) > 2: continue
        if all(y < top + 19 for _, y in b) and not any(abs(x - a) <= 6 and abs(y - c) <= 6 for x, y in b for a, c in wr):
            continue  # face details (eyes, mouth) in the head zone, unless a fist is right there
        ring = {(x + dx, y + dy) for x, y in b for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - set(b)
        if not all(col(*r) in SKIN | WRAPS for r in ring): continue
        near_hand = any(abs(x - a) <= 6 and abs(y - c) <= 6 for x, y in b for a, c in wr)
        if len(b) == 1 or near_hand: out.append(b[0])
    # filled black on the hands: any 2x2 block of near-black within 6px of a
    # wrap band, even when it joins the outline (lines there are 1px)
    for x, y in sorted(blk):
        ring = [col(x + dx, y + dy) for dx in (-1, 0, 1, 2) for dy in (-1, 0, 1, 2)]
        if {(x + 1, y), (x, y + 1), (x + 1, y + 1)} <= blk and near([(x, y)]) and \
                all(c in SKIN | WRAPS | {OUTLINE} for c in ring):  # enclosed by hand, not an outline junction
            if not any(abs(x - a) <= 2 and abs(y - c) <= 2 for a, c in out): out.append((x, y))
    return out


def holes(f):
    """Transparent pixels enclosed by the body (not reachable from the canvas
    edge). In game they show the stage through the sprite; on dark stages
    they read as black spots."""
    p, (w, h) = f.load(), f.size
    empty = {(x, y) for y in range(h) for x in range(w) if not p[x, y][3]}
    outside = [b for b in blobs(empty, eight=False)
               if any(x in (0, w - 1) or y in (0, h - 1) for x, y in b)]
    reach = {pt for b in outside for pt in b}
    return [b for b in blobs(empty - reach, eight=False)]


def wrap_bulge(f):
    """Wrap bands wider than the forearm. For each wrap blob: its long axis is
    across the arm, the arm runs perpendicular. Body width is measured across
    the arm 4-5px either side of the band; the band (plus 1px outline each
    side) must not exceed the narrower of those (the forearm) by more than 1px."""
    p, (w, h) = f.load(), f.size
    body = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3] and p[x, y][:3] not in VFX
    out = []
    for b in blobs({(x, y) for y in range(h) for x in range(w) if p[x, y][3] and p[x, y][:3] in WRAPS}):
        if not 4 <= len(b) <= 40: continue  # bigger white shapes are smears/VFX, not wraps
        cx = sum(x for x, _ in b) / len(b); cy = sum(y for _, y in b) / len(b)
        sxx = sum((x - cx) ** 2 for x, _ in b); syy = sum((y - cy) ** 2 for _, y in b)
        sxy = sum((x - cx) * (y - cy) for x, y in b)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
        ux, uy = math.cos(ang), math.sin(ang)  # across the arm
        vx, vy = -uy, ux                       # along the arm
        proj = [(x - cx) * ux + (y - cy) * uy for x, y in b]
        band = max(proj) - min(proj) + 1 + 2

        def span(d):
            ox, oy = cx + vx * d, cy + vy * d
            if not body(round(ox), round(oy)): return 0
            n = 1
            for s in (1, -1):
                k = 1
                while body(round(ox + s * k * ux), round(oy + s * k * uy)): k += 1
                n += k - 1
            return n
        sides = [max(span(s * 4), span(s * 5)) for s in (1, -1)]
        fore = min(sides) if min(sides) >= 3 else 0  # skip when the arm isn't measurable
        if fore and band > fore + 1:
            out.append((round(cx), round(cy), round(band), fore))
    return out


def bands(f):
    """Wrap bands with a local frame: v points from the band toward the fist
    (the shorter run of body along the arm), u across the arm."""
    p, (w, h) = f.load(), f.size
    body = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3] and p[x, y][:3] not in VFX
    out = []
    for b in blobs({(x, y) for y in range(h) for x in range(w) if p[x, y][3] and p[x, y][:3] in WRAPS}):
        if not 4 <= len(b) <= 40: continue
        cx = sum(x for x, _ in b) / len(b); cy = sum(y for _, y in b) / len(b)
        sxx = sum((x - cx) ** 2 for x, _ in b); syy = sum((y - cy) ** 2 for _, y in b)
        sxy = sum((x - cx) * (y - cy) for x, y in b)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        run = lambda s: next(k for k in range(1, 60) if not body(round(cx + s * k * vx), round(cy + s * k * vy)))
        if run(-1) < run(1): vx, vy, ux, uy = -vx, -vy, -ux, -uy
        if run(1) >= 40: continue  # not an arm end
        out.append(dict(c=(cx, cy), u=(ux, uy), v=(vx, vy), px=b))
    return out


def wrists(f):
    """For each wrap band: how wide the fist and the forearm each join it
    (contact across the arm, in px), and the fist centroid in band-local
    (u, v) coordinates for frame-to-frame comparison."""
    p, (w, h) = f.load(), f.size
    body = lambda x, y: 0 <= x < w and 0 <= y < h and p[x, y][3] and p[x, y][:3] not in VFX
    res = []
    for bd in bands(f):
        (cx, cy), (ux, uy), (vx, vy), b = bd["c"], bd["u"], bd["v"], set(bd["px"])
        half = max((x - cx) * vx + (y - cy) * vy for x, y in b)
        lo = min((x - cx) * vx + (y - cy) * vy for x, y in b)
        contact = {1: set(), -1: set()}
        for x, y in b:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in b or not body(*n): continue
                if p[n[0], n[1]][:3] == OUTLINE: continue  # outline doesn't hold the hand on
                s = (n[0] - cx) * vx + (n[1] - cy) * vy
                side = 1 if s > (half + lo) / 2 else -1
                contact[side].add(round((n[0] - cx) * ux + (n[1] - cy) * uy))
        # the fist: skin/wrap-free body pixels on the fist side, flood-filled
        # (no outline) from the band contact, within 9px of the band centre
        seeds = [(x + dx, y + dy) for x, y in b for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                 if (x + dx, y + dy) not in b and body(x + dx, y + dy)
                 and p[x + dx, y + dy][:3] != OUTLINE
                 and (x + dx - cx) * vx + (y + dy - cy) * vy > (half + lo) / 2]
        fist, st = set(seeds), list(seeds)
        while st:
            x, y = st.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in fist or n in b or not body(*n) or p[n[0], n[1]][:3] in (OUTLINE,) or \
                        math.dist(n, (cx, cy)) > 9 or (n[0] - cx) * vx + (n[1] - cy) * vy <= lo:
                    continue
                fist.add(n); st.append(n)
        U = lambda pt: (pt[0] - cx) * ux + (pt[1] - cy) * uy
        bu = [U(pt) for pt in b]
        fu_ = [U(pt) for pt in fist]
        over = max(max(fu_) - max(bu), min(bu) - min(fu_)) if fist else 0
        fwidth = (max(fu_) - min(fu_) + 1) if fist else 0
        fu = sum(fu_) / len(fu_) if fist else 0
        fv = sum((x - cx) * vx + (y - cy) * vy for x, y in fist) / len(fist) if fist else 0
        res.append(dict(c=(round(cx), round(cy)), fist_join=len(contact[1]), arm_join=len(contact[-1]),
                        fist=(fu, fv), n=len(fist), over=over, fwidth=fwidth,
                        ang=math.atan2(vy, vx)))
    return res


import json, os


def limb_lengths(rig):
    """{limb: (upper, lower, reach)} from shoulder/hip, elbow/knee, wrist/ankle points."""
    return {k: (math.dist(a, b), math.dist(b, c), math.dist(a, c)) for k, (a, b, c) in rig.items()}


def wrap(p, kx, ky, ax, ay):
    n = math.hypot(ax, ay); ax, ay = ax / n, ay / n
    ds = [(x - kx) * ax + (y - ky) * ay for y in range(ky - 14, ky + 14) for x in range(kx - 14, kx + 14)
          if p[x, y][3] and p[x, y][:3] == WRAP]
    return (min(ds), max(ds)) if ds else (None, None)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("strip"); a.add_argument("--frame-w", type=int, default=96)
    a.add_argument("--bob", type=int, help="override preset hip-row tolerance")
    a.add_argument("--lean", type=int, help="override preset waist-vs-ribcage tolerance")
    a.add_argument("--airborne", help='frames to skip ground/hip-row checks: "all" or e.g. 2,3,4')
    a.add_argument("--template", default=ROOT + "sprites/idle_strip8.png")
    a.add_argument("--legacy-outline", action="store_true")
    a.add_argument("--rig", help="keypoints JSON (default tools/rigs/<anim>.json if present)")
    a.add_argument("--waive", nargs="*", default=[],
                   help='accept a by-eye-approved flag, e.g. 8:WRIST 15:FIST (frame:check name)')
    a.add_argument("--wrap", nargs="*", default=[], help="frame:kx,ky,ax,ay")
    o = a.parse_args()
    if o.legacy_outline:
        EDGE_OK.clear(); EDGE_OK.update(LEGACY_EDGE)
    name = re.sub(r"_strip\d+$", "", o.strip.replace("\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0])
    pre = PRESETS.get(name, GROUNDED)
    bob = o.bob if o.bob is not None else pre["bob"]
    lean = o.lean if o.lean is not None else pre["lean"]
    air = o.airborne if o.airborne is not None else pre["airborne"]
    air = "all" if air == "all" else set(map(int, air.split(","))) if isinstance(air, str) else air
    print(f"{name}: bob<={bob}px, lean<={lean}px, airborne={'all' if air == 'all' else sorted(air) or 'none'}"
          + ("" if name in PRESETS else " (no preset: grounded defaults)"))
    t = stats(frames(o.template, 96)[0])
    rigdir = ROOT + "tools/rigs/"
    ref = limb_lengths(json.load(open(rigdir + "idle.json"))["frames"]["0"])
    rp = o.rig or (rigdir + name + ".json")
    rig = json.load(open(rp))["frames"] if os.path.exists(rp) and name != "idle" else {}
    if rig: print(f"   limb keypoints from {os.path.basename(rp)} for frames {sorted(map(int, rig))}")
    fails = 0
    prev_ws = []
    for i, f in enumerate(frames(o.strip, o.frame_w)):
        s, bad = stats(f), []
        off = 0 if o.frame_w == 96 else 8  # attack canvas origin is 8px lower
        if not (air == "all" or i in air):
            dg = s["ground"] - t["ground"] - off
            if dg: bad.append(f"ground {s['ground']} ({dg:+d})")
            if s["hip"] is not None and abs(s["hip"] - off - t["hip"]) > bob:
                bad.append(f"hip row {s['hip'] - off} vs {t['hip']} (bob>{bob})")
        if s["hip_cx"] and s["torso_cx"] and abs(s["hip_cx"] - s["torso_cx"]) > lean:
            bad.append(f"waist off torso by {s['hip_cx'] - s['torso_cx']:+.1f}px")
        if s["off"]: bad.append(f"{len(s['off'])} off-palette colours")
        if len(s["gaps"]) > (6 if o.legacy_outline else 0): bad.append(f"{len(s['gaps'])} non-outline edge px e.g. {s['gaps'][:3]}")
        if s["warm"] and not o.legacy_outline:
            bad.append(f"{s['warm']} warm-brown line px (#3a231c/#5c372a): lines are #191418 now")
        parts, necks = anatomy(f)
        if len(parts) > 1:
            bad.append("DETACHED: " + ", ".join(f"{len(b)}px blob near {min(b)}" for b in parts[1:4]))
        if necks:
            bad.append("THIN NECK: " + ", ".join(f"{len(b)}px part near {min(b)} joined by 1px" for b in necks[:3]))
        hl = holes(f)
        small = [b for b in hl if len(b) <= 8]  # pinholes = bug; bigger = likely real negative space
        if small:
            bad.append("HOLES (see-through spots): " + ", ".join(f"{len(b)}px at {min(b)}" for b in small[:5]))
        for b in [b for b in hl if len(b) > 8][:3]:
            print(f"   warn F{i}: {len(b)}px enclosed gap at {min(b)} (fine if it's real space between limbs)")
        sp = specks(f)
        if sp and not o.legacy_outline: bad.append(f"black specks in skin/wraps at {sp[:5]}")
        for cx, cy, band, fore in wrap_bulge(f):
            bad.append(f"wrap at ({cx},{cy}) {band}px wide vs forearm {fore}px: sticks out")
        ws = wrists(f)
        for wr_ in ws:
            if wr_["fist_join"] < 2 or wr_["arm_join"] < 2:
                bad.append(f"WRIST at {wr_['c']}: fist joins band {wr_['fist_join']}px, forearm {wr_['arm_join']}px (need >=2)")
            elif wr_["n"] >= 6 and wr_["fwidth"] >= 5 and abs(wr_["fist"][0]) > 0.7 * wr_["fwidth"] / 2 \
:
                bad.append(f"WRIST at {wr_['c']}: fist centre is {wr_['fist'][0]:+.1f}px off the wrap's centre "
                           f"(fist {wr_['fwidth']:.0f}px wide): fist slid off the wrist")
        for wr_ in ws:  # fist jumping relative to its wrap since the previous frame
            m = min(prev_ws, key=lambda q: math.dist(q["c"], wr_["c"]), default=None)
            if m and math.dist(m["c"], wr_["c"]) <= 12 and m["n"] and wr_["n"]:
                turn = abs((wr_["ang"] - m["ang"] + math.pi) % (2 * math.pi) - math.pi)
                if turn > math.radians(25): continue          # arm rotating: not comparable
                if abs(wr_["n"] - m["n"]) > 0.3 * max(wr_["n"], m["n"]): continue  # smear/effect joined the fist
                du, dv = wr_["fist"][0] - m["fist"][0], wr_["fist"][1] - m["fist"][1]
                if abs(du) > 2.5 or abs(dv) > 2.5:
                    bad.append(f"FIST SHIFT at {wr_['c']}: fist moved {du:+.1f}px across / {dv:+.1f}px along the arm vs F{i - 1}")
        prev_ws = ws
        pw = f.load()
        for b in blobs({(x, y) for y in range(f.size[1]) for x in range(f.size[0]) if pw[x, y][3] and pw[x, y][:3] in WRAPS}):
            if 46 <= len(b) <= 90:  # idle F1's largest wrap blob is 39px
                print(f"   warn F{i}: {len(b)}px white block at {min(b)}: whole fist painted as wrap, or a smear?")
        if s["strays"]: bad.append(f"stray px {s['strays'][:4]}")
        for w in o.wrap:
            fr, v = w.split(":")
            if int(fr) == i:
                kx, ky, ax, ay = map(int, v.split(","))
                lo, hi = wrap(s["p"], kx, ky, ax, ay)
                if lo is None or not (4.5 <= lo and hi < 8.5):
                    bad.append(f"wrap at ({kx},{ky}) spans {lo}..{hi}px, want 5..8")
        waived = [b_ for b_ in bad if any(w_.split(":")[0] == str(i) and b_.startswith(w_.split(":")[1])
                                          for w_ in o.waive)]
        for b_ in waived: print(f"   waived F{i}: {b_}")
        bad = [b_ for b_ in bad if b_ not in waived]
        for limb, (up, lo_, reach) in limb_lengths(rig.get(str(i), {})).items():
            ru, rl, _ = ref[limb]
            full = ru + rl
            for nm, v, r in (("upper", up, ru), ("lower", lo_, rl), ("reach", reach, full)):
                if v > r * 1.10 + 1:
                    bad.append(f"LIMB LENGTH {limb} {nm} {v:.1f}px vs idle {r:.1f}px (+{(v / r - 1) * 100:.0f}%)")
        fails += bool(bad)
        print(f"F{i}: " + ("OK" if not bad else "FAIL  " + "; ".join(bad)))
    print("FAILED FRAMES:", fails)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
