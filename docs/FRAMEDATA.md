# Jacques — frame data and hitbox check (2026-12-16)

Goal (Isaiah): a **fast swordie with rushdown potential and good spacing**.
Regenerate the numbers with `python tools/framedata.py scripts/attacks` (add `--hitboxes` for every box). Regenerate the boards
with `python tools/board_hitboxes.py <out.png> <moves...>`: red is the blade, yellow the tipper, the magenta outline Bloodlust's blood edge.
Boards: `docs/boards/hitboxes_{ground,aerials,strongs,nspecial,specials}.png`.

Frames are 60 per second. **Start** is the first active frame. **Endlag** is the frames after the last hitbox ends. **Land** is landing lag.

## After this pass

| Move | Start | Active | Total | Endlag | Land | Damage | Whifflag | Was |
|---|---|---|---|---|---|---|---|---|
| Jab | **4** | 4 (flurry to 29) | 50 | 21 | | 1–5 | yes | start 6 |
| Ftilt | **7** | 7–15 | 28 | 13 | | 3–8 | yes | start 8 |
| Utilt | 6 | 6–15 | 27 | 12 | | 5–8 | yes | |
| Dtilt | 5 | 5–7 | 17 | 10 | | 4–6 | yes | |
| Dash attack | **9** | 9–13 | 30 | **17** | | 5–9 | yes | start 10, endlag 20 |
| Nair | 6 | 6–20 | 32 | 12 | **5** | 2–4 | yes | land 6 |
| Fair | **7** | 7–9 | 23 | **14** | **5** | 5–8 | yes | start 8, endlag 19, land 7 |
| Bair | 7 | 7–9 | 24 | **15** | **7** | 6–10 | yes | endlag 17, land 8 |
| Uair | **8** | 8–11 | 26 | **15** | **6** | 6–9 | yes | start 10, endlag 18, land 7 |
| Dair | 10 | 10–12 | 29 | **17** | **8** | 5–9 | yes | endlag 19, land 9 |
| Fstrong | **13** | 13–17 | 37 | 20 | | 10–16 | yes | start 16 |
| Ustrong | 11 | 11–19 | 39 | 20 | | 12–16 | yes | |
| Dstrong | **12** | 12–17 | 39 | 22 | | 13–15 | yes | start 14 |
| NSpecial | 7 per hit 1, then 6 per chained swing | | | | | 1–7 | yes (endings) | |
| FSpecial | **13** | 13–22 | 42 | 20 | | 5–10 | yes | start 16 |
| USpecial | 7 | 7–29 | 48 | 19 | | 2–7 | | |
| DSpecial | counter | | | | | 11 | | |

**Whifflag:** RoA makes a whifflag window half again as long when the move misses.
- Every move has it on its recovery: jab (the recovery after hit 1 or the finisher), tilts, dash attack, aerials, strongs, FSpecial, and each NSpecial ending.
- NSpecial: attack_update.gml ends those windows itself, so it stretches them the same way. A miss still chains on the same frame; only stopping costs more.
- USpecial (ends in pratfall) and DSpecial (a counter) have none.
- The Endlag column above is the on-hit (or on-shield) value.

**Movement:**

| Stat | Was | Now |
|---|---|---|
| walk | 3.1 | 3.3 |
| initial dash | 7.4 | 7.8 |
| dash | 6.2 | 6.8 |
| air max speed | 4.6 | 4.9 |
| air accel | 0.30 | 0.32 |

That puts him between Kiryu (dash 5.7, air 4.3) and TheMH06's Roy (dash 7.5, air 5.0). Bloodlust still raises them on top.

## Comparison (Workshop characters on this machine, read with the same tool)

| | Jab | Ftilt | Fair start / endlag / land | Bair | Uair | Fstrong | Whifflag |
|---|---|---|---|---|---|---|---|
| Jacques | 4 | 7 | 7 / 14 / 5 | 7 / 15 / 7 | 8 / 15 / 6 | 13 | everything but USpecial, DSpecial |
| Kiryu (AnuraPixel) | 4 | 10 | 13 / 18 / 8 | 7 / 11 / 6 | 15 / 13 / 9 | 17 | everything |
| Roy (TheMH06) | 5 | 8 | 9 / 15 / 4 | 9 / 18 / 6 | 7 / 19 / 7 | 14 | everything |
| Mechlair (MedK, tome123) | 7 | 8 | 8 / 15 / 6 | 8 / 17 / 9 | 10 / 18 / 8 | 12 | everything |

## Hitbox fixes from the boards
- **NSpecial:** the cutting swings swept past their boxes. The boxes were enlarged to cover the whole arc on:
  - hit 1;
  - 2 up and 2 forward;
  - 3 up (now also covers the front of the swing);
  - the 4 up launcher.
- **Utilt** (second hit, high front): the box sat inside the arc; it was moved out over it.
- **Bair:** added a one-frame box low behind, where the cut rises from.
- Everything else lines up with the art: tippers on the point, blood edges just past them, nair's ring round the waist, uair's arc.

## NSpecial combo (2026-12-16)
`python tools/sim_nspecial.py` (add `--air`) simulates all 27 routes.
- Targets: three weights (knockback_adj 0.9 / 1.0 / 1.2), DI -18 / 0 / +18, and starting 50 / 70 / 90 px away.
- Worst case: every hit lands on its first active frame.

Result:

| | Every route connects up to | At 80% | At 100% |
|---|---|---|---|
| Ground | 70% | 727 / 729 | 711 / 729 |
| Air | 60% | 721 / 729 | 707 / 729 |

The tuning that got it there:
- Hits 1-3 (blade and tipper): 65°, BKB 3.5 (tipper 4), KBS 0.05, hitstun x1.45, DI x0.35, SDI x0.5.
- Flurry stabs: 70°, BKB 3, hitstun x1.5.
- Taller boxes on the floor sweep, lunge and flurry, and a low front box on the launcher's first two frames.
- A step forward on every swing: H speed 3 (2 for the flurry).
- In the air, his H speed is damped x0.9 a frame and his fall held to 0.5 once a swing has hit.

**Hit-cancel into NSpecial:** press special during a jab or tilt hit and NSpecial starts as hitpause ends. Hit 1 is out 7 frames later.

| Links into hit 1 | Does not link |
|---|---|
| Jab 1, the flurry | Jab finisher tipper (2/18 cases) |
| Ftilt cut and thrust blade | Ftilt tipper (3/18) |
| Utilt early hits | Utilt apex and behind |
| Dtilt blade | Dtilt tipper (7/18) |

So the sourspot confirms and the tipper kills.

## Still to watch in game
- NSpecial chaining after 3 frames of each swing's ending, and whether hits 1–3 keep the opponent close enough.
- Fair is now the main spacing tool (5 landing lag, 14 endlag). If it walls out too hard, raise its endlag first.
- The jab at 4 frames out of shield: if it is too strong, its first window goes back to 4 frames (startup 5).
