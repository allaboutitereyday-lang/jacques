# Jacques — Kit Draft v0.1 (for Isaiah's approval)

Elegant vampiric fencer. Wins neutral by **spacing**: the rapier tip is the sweetspot on nearly every move.
Hilt/blade-body hits are weak "sourspots". Landing tippers feeds **Bloodlust**.

## Scale & art (matches Kiryu)
- `small_sprites = 1` (drawn 1x, shown 2x). Jacques ~38px tall (Kiryu ~35): taller, slimmer, longer legs.
- Movement canvas `80×56`, origin `(32, 51)` (ground row 51). Attack canvas `128×64`, origin `(48, 59)` (room for the rapier).
- Palette `palettes/jacques.gpl`: 19 colours, flat 2–3 tone clusters, solid `#191418` outline (Kiryu look).
- Shader slots: 0 coat, 1 gold trim, 2 hair, 3 skin, 4 blood. Outline and blade steel protected.
- Kept from concept: long black cape with gold edge, swept blond hair, red eyes, bloodied blade. Helmet dropped.

## Bloodlust (unique mechanic)
- Meter 0–100, a blood vial above his damage on the HUD (`draw_hud.gml`, art from `tools/build_bloodlust.py`).
- **Gain:** every hit fills it by its damage ×1.2, tippers ×2.4 (tipper hitboxes carry custom value 80). A DSpecial counter adds 20.
- **Loss:** −10 when he's hit; after 3 s without landing a hit it drains 3 per second. Empties on death.
- **Full:** it runs for **8 seconds**, the vial draining as it goes, then empties (Isaiah's pick: timed drain).
  - **Stats:** walk, dash, air speed, air accel and jump drift ×1.12.
  - **Blood edge (normals):** jab, tilts, dash attack, aerials and strongs deal +20% damage and +10% knockback and hit
    with a blood splash. Every tipper on the jab, tilts, dash attack and aerials gets a blood-edge hitbox 24 px further
    along the blade (custom value 81; `hitbox_init.gml` removes it while Bloodlust is off).
  - **Look:** outline pulses dark red to blood red, a red haze round him (`pre_draw.gml`), blood drips off him.
  - **Blood blade** (Isaiah's pick B, soaked tip, `docs/boards/bloodblade_options.png`): the outer half of the rapier
    is coated in blood with drips hanging off it, in every animation. `tools/build_bloodblade.py` finds the blade in
    each strip and writes a `<name>_bl` copy (plus the offsets in `load.gml` and the list in `init.gml`);
    `animation.gml` swaps the copies in while Bloodlust runs. Rerun it after re-exporting any strip.
- Numbers are first guesses: tune from playtests.

## Normals (T = tipper)
| Move | Idea | Notes |
|---|---|---|
| Jab | Single thrust → multi-hit stab flurry (loops) → finishing thrust | Thrust, then rapid stabs high/low; finisher has T |
| Ftilt | Coupé: high crescent cut, then a level thrust | Two hits; the thrust has T at max range |
| Utilt | Overhead arc flourish, front to back | Anti-air, T at arc apex |
| Dtilt | Crouching low lunge at the shins | Fast, low profile, T |
| Dattack | Flèche: running leap, back leg swinging past the front, arm dead straight | T on the point; the speed carries him through on a whiff |
| Fstrong | Blood lance: lunges and flings the blood off the blade as a spear | Kill move; the lance is the T and reaches past the blade |
| Ustrong | Crimson geyser: salute charge, thrust up, blood erupts off the point | Kill move; the geyser is the T; the rising thrust catches grounded foes |
| Dstrong | Blood thorns: stabs down, blood pools out both sides and erupts into thorns | Hits both sides, front stronger, covers rolls |
| Nair | Blade pirouette: one turn with the rapier held flat, then a flick | Four light spin hits and a finisher, no T, combo starter |
| Fair | Flying lunge: body long and flat, arm dead straight | Main spacing aerial, T on the point |
| Bair | Backhand cut: crescent behind him, legs kick forward | Fast, strong, T at the end of the cut |
| Uair | Unfurl (after MedK and tome123's Mechlair): curls into a ball, then one tall arc from behind, over the head, to low in front, a crown of blood off the top | One big hit; T is the band along the top of the arc |
| Dair | Diagonal stab: leans over, stabs down and forward | T spikes at an angle, blade pops up |

## Specials
Every special hit throws a blood-splash hit effect (sprites/blood_splash_strip6.png); so does the bolt when it breaks.
- **NSpecial — Combo slash** (after Marth; route idea from TheMH06's Workshop Roy): four swings. Press special or attack again during a swing or its ending to chain the next; the stick picks it.
  - Hit 1: rising cut.
  - Hit 2: up, high cut / forward, cut down / down, low stab.
  - Hit 3: up, over the top (reaches behind) / forward, flat chest sweep / down, floor sweep.
  - Hit 4: up, launcher / forward, lunge with a tipper / down, a flurry of four stabs.
  - Under Bloodlust the forward lunge flings the blood bolt off the point. Hangs in the air while swinging.
  - Hits 1-3 are a true combo into whichever swing comes next, on the ground and in the air, from 0% to about 60-70%. Each one puts the target in the same spot in front of him, at 65°, with low flat knockback, longer hitstun (x1.45) and less DI (x0.35) and SDI (x0.5). He steps forward on each swing, and in the air nearly stops falling once a swing has hit. `tools/sim_nspecial.py` checks every route.
  - Jab and tilts cancel into it on hit: press special during the hit. The sourspot hits link into the rising cut; the tippers send too far, by design.
- **FSpecial — Blood whip:** the blood on the blade lashes out as a long whip that unfurls, cracks at full reach and snaps back into a coil. The end of the whip (the crack) is the tipper.
- **USpecial — Crimson corkscrew:** a rising thrust straight up, a ribbon of blood spiralling round him; four light hits on the way up, then the point bursts (finisher). Pratfall after.
- **DSpecial — Blood ward:** paints a ring of blood in the air with the point, slowly, like a brush flourish, and holds it on the point; the counter is live while he paints and holds it. A blow landing while it is up is caught in a white flash and the ring bursts out into thorns with a shockwave (+20 Bloodlust once that is wired up).
- **Taunt — Salut:** the fencer's salute: blade raised straight up before his face while a glint runs up it, swept down and out to the side, and a small bow.

## Open for Isaiah
1. Numbers above are starting values; tune after playtesting.
2. Frenzy uses Bleed, not a heal (Isaiah, 2026-12-15).

## Art credits
- Character concept: painting by Bulgakova Anastasia. The character select card (`charselect.png`, built by `tools/css_card.py`) is redrawn after it.
- Sprite base and style: Kiryu by AnuraPixel (Workshop 3793740733).
- Move references: Roy by TheMH06 (Workshop 3791348011), Mechlair by MedK and tome123 (Workshop 1924848558).
