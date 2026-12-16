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
- Meter 0–100, shown as a thin blood vial on the HUD.
- **Gain:** tipper hit +12, sourspot +4, successful DSpecial counter +20. **Decay:** −1 per second after 3s without hitting.
- **Tiers:**
  - **Thirst (≥50):** blade drips, tippers deal +1 damage and gain +10% knockback.
  - **Frenzy (100):** eyes and blade glow. Next tipper **drains**: applies Bleed (1% per second for 4s) and empties the meter.
- **Spend:** NSpecial and USpecial have empowered versions that consume 50.
- **Risk:** while ≥50, Jacques takes +5% knockback (bloodlust makes him reckless). Getting hit loses 15.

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
| Uair | Overhead arc: point sweeps front, over the head, to behind | Wide juggle, T at the apex |
| Dair | Diagonal stab: leans over, stabs down and forward | T spikes at an angle, blade pops up |

## Specials
Every special hit throws a blood-splash hit effect (sprites/blood_splash_strip6.png); so does the bolt when it breaks.
- **NSpecial — Blood bolt:** blade cocked over the shoulder while a bead of blood swells on the point, then whipped forward with a smear of blood; the bead tears off the point and flies as a projectile. Hold to charge: 24+ frames throws the big bolt. (Empowered version: to be decided with Bloodlust.)
- **FSpecial — Blood whip:** the blood on the blade lashes out as a long whip that unfurls, cracks at full reach and snaps back into a coil. The end of the whip (the crack) is the tipper.
- **USpecial — Crimson corkscrew:** a rising thrust straight up, a ribbon of blood spiralling round him; four light hits on the way up, then the point bursts (finisher). Pratfall after.
- **DSpecial — Blood ward:** paints a ring of blood in the air with the point, slowly, like a brush flourish, and holds it on the point; the counter is live while he paints and holds it. A blow landing while it is up is caught in a white flash and the ring bursts out into thorns with a shockwave (+20 Bloodlust once that is wired up).
- **Taunt — Salut:** the fencer's salute: blade raised straight up before his face while a glint runs up it, swept down and out to the side, and a small bow.

## Open for Isaiah
1. Numbers above are starting values; tune after playtesting.
2. Frenzy uses Bleed, not a heal (Isaiah, 2026-12-15).
