# Jacques — frame data and hitbox check (2026-12-16)

Goal (Isaiah): a **fast swordie with rushdown potential and good spacing**.
Regenerate the numbers with `python tools/framedata.py scripts/attacks` (add `--hitboxes` for every box). Regenerate the boards
with `python tools/board_hitboxes.py <out.png> <moves...>`: red is the blade, yellow the tipper, the magenta outline Bloodlust's blood edge.
Boards: `docs/boards/hitboxes_{ground,aerials,strongs,nspecial,specials}.png`.

Frames are 60 per second. **Start** is the first active frame. **Endlag** is the frames after the last hitbox ends. **Land** is landing lag.

## After this pass

| Move | Start | Active | Total | Endlag | Land | Damage | Whifflag | Was |
|---|---|---|---|---|---|---|---|---|
| Jab | **4** | 4 (flurry to 29) | 50 | 21 | | 1–5 | | start 6 |
| Ftilt | **7** | 7–15 | 28 | 13 | | 3–8 | | start 8 |
| Utilt | 6 | 6–15 | 27 | 12 | | 5–8 | | |
| Dtilt | 5 | 5–7 | 17 | 10 | | 4–6 | | |
| Dash attack | **9** | 9–13 | 30 | **17** | | 5–9 | yes | start 10, endlag 20 |
| Nair | 6 | 6–20 | 32 | 12 | **5** | 2–4 | | land 6 |
| Fair | **7** | 7–9 | 23 | **14** | **5** | 5–8 | | start 8, endlag 19, land 7 |
| Bair | 7 | 7–9 | 24 | **15** | **7** | 6–10 | | endlag 17, land 8 |
| Uair | **8** | 8–11 | 26 | **15** | **6** | 6–9 | yes | start 10, endlag 18, land 7 |
| Dair | 10 | 10–12 | 29 | **17** | **8** | 5–9 | yes | endlag 19, land 9 |
| Fstrong | **13** | 13–17 | 37 | 20 | | 10–16 | yes | start 16 |
| Ustrong | 11 | 11–19 | 39 | 20 | | 12–16 | yes | |
| Dstrong | **12** | 12–17 | 39 | 22 | | 13–15 | yes | start 14 |
| NSpecial | 7 per hit 1, then 6 per chained swing | | | | | 1–7 | | |
| FSpecial | **13** | 13–22 | 42 | 20 | | 5–10 | yes | start 16 |
| USpecial | 7 | 7–29 | 48 | 19 | | 2–7 | | |
| DSpecial | counter | | | | | 11 | | |

**Whifflag rule:** RoA adds half again to a whifflag window's length when the move misses.
- The pokes have no whifflag, so their endlag is the same whether they hit or miss: jab, tilts, nair, fair, bair. That is the spacing identity: a well-spaced whiff is safe.
- The commitment moves have it: dash attack, strongs, FSpecial, uair, dair.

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
| Jacques | 4 | 7 | 7 / 14 / 5 | 7 / 15 / 7 | 8 / 15 / 6 | 13 | commitment moves |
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

## Still to watch in game
- NSpecial chaining after 3 frames of each swing's ending, and whether hits 1–3 keep the opponent close enough.
- Fair is now the main spacing tool (5 landing lag, 14 endlag). If it walls out too hard, raise its endlag first.
- The jab at 4 frames out of shield: if it is too strong, its first window goes back to 4 frames (startup 5).
